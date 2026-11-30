# Exercise the native Flips common dialogs and reopen the first saved ROM for a second patch.
[CmdletBinding()]
param([Parameter(Mandatory)] [string]$Executable)
$ErrorActionPreference = 'Stop'
if ([Runtime.InteropServices.RuntimeInformation]::OSArchitecture -ne 'Arm64' -or !$IsWindows) {
    throw 'Run on Windows ARM64 with PowerShell 7.'
}
$gui = (Resolve-Path -LiteralPath $Executable).Path
$cli = (Resolve-Path -LiteralPath (Join-Path (Split-Path $gui) 'flips.exe')).Path
foreach ($program in @($gui, $cli)) {
    $data = [IO.File]::ReadAllBytes($program)
    $pe = [BitConverter]::ToInt32($data, 0x3c)
    if ([BitConverter]::ToUInt32($data, $pe) -ne 0x4550 -or [BitConverter]::ToUInt16($data, $pe + 4) -ne 0xaa64) {
        throw "Expected an ARM64 PE executable at $program"
    }
}

Add-Type -TypeDefinition @'
using System;
using System.Text;
using System.Diagnostics;
using System.Collections.Generic;
using System.Runtime.InteropServices;
using System.Linq;
using System.Threading;

public static class FlipsDialogs {
    delegate bool EnumProc(IntPtr w, IntPtr p);
    [DllImport("user32")] static extern bool EnumWindows(EnumProc cb, IntPtr p);
    [DllImport("user32")] static extern bool EnumChildWindows(IntPtr w, EnumProc cb, IntPtr p);
    [DllImport("user32")] static extern int GetWindowThreadProcessId(IntPtr w, out int pid);
    [DllImport("user32", CharSet=CharSet.Unicode)] static extern int GetClassName(IntPtr w, StringBuilder s, int size);
    [DllImport("user32")] static extern int GetDlgCtrlID(IntPtr w);
    [DllImport("user32")] static extern IntPtr GetParent(IntPtr w);
    [DllImport("user32")] static extern bool IsWindowVisible(IntPtr w);
    [DllImport("user32")] static extern bool IsWindowEnabled(IntPtr w);
    [DllImport("user32", CharSet=CharSet.Unicode)] static extern bool PostMessage(IntPtr w, uint msg, IntPtr wp, IntPtr lp);
    [DllImport("user32", CharSet=CharSet.Unicode, EntryPoint="SendMessageTimeoutW")] static extern IntPtr SetText(
        IntPtr w, uint msg, IntPtr wp, string text, uint flags, uint timeout, out IntPtr result);
    [DllImport("user32", CharSet=CharSet.Unicode, EntryPoint="SendMessageTimeoutW")] static extern IntPtr ReadText(
        IntPtr w, uint msg, IntPtr wp, StringBuilder text, uint flags, uint timeout, out IntPtr result);
    static string Class(IntPtr w) {
        var s = new StringBuilder(200);
        GetClassName(w, s, s.Capacity);
        return s.ToString();
    }
    static string Text(IntPtr w) {
        var s = new StringBuilder(512);
        ReadText(w, 0x000D, (IntPtr)s.Capacity, s, 2, 1000, out _);
        return s.ToString();
    }
    static List<IntPtr> Windows(int pid) {
        var list = new List<IntPtr>();
        EnumWindows((w,p) => {GetWindowThreadProcessId(w, out int owner);
            if (owner == pid && IsWindowVisible(w)) list.Add(w); return true;}, IntPtr.Zero);
        return list;
    }
    static List<IntPtr> Children(IntPtr w) {
        var list = new List<IntPtr>();
        EnumChildWindows(w, (child,p) => {list.Add(child); return true;}, IntPtr.Zero);
        return list;
    }
    static string Describe(IntPtr w) { return Class(w) + "/" + GetDlgCtrlID(w) + " '" + Text(w) + "'"; }
    static IntPtr Wait(Process app, string label, Func<IntPtr, bool> match) {
        var time = Stopwatch.StartNew();
        while (!app.HasExited && time.Elapsed.TotalSeconds < 20) {
            var target = Windows(app.Id).FirstOrDefault(match);
            if (target != IntPtr.Zero) return target;
            Thread.Sleep(100);
        }
        var windows = Windows(app.Id).SelectMany(w => new []{w}.Concat(Children(w)));
        throw new Exception("Waiting for " + label + ". Visible windows and controls: " +
                            String.Join(", ", windows.Take(100).Select(Describe)));
    }
    static void Click(IntPtr button) {
        if (button == IntPtr.Zero || !PostMessage(button, 0x00F5, IntPtr.Zero, IntPtr.Zero))
            throw new Exception("Unable to click the expected button");
    }
    public static void Apply(Process app) {
        var main = Wait(app, "Apply Patch button", w => Class(w) == "floatingmunchers" && IsWindowEnabled(w) &&
                        Children(w).Any(c => Text(c) == "Apply Patch"));
        Click(Children(main).Single(c => Class(c) == "Button" && Text(c) == "Apply Patch"));
    }
    static bool FileNameEdit(IntPtr control, IntPtr dialog) {
        if (Class(control) != "Edit" || !IsWindowVisible(control) || !IsWindowEnabled(control)) return false;
        // The Windows 11 Save dialog hosts the filename inside a DirectUI combo.
        if (GetDlgCtrlID(control) == 1001 && Class(GetParent(control)) == "ComboBox") return true;
        for (var w = control; w != IntPtr.Zero && w != dialog; w = GetParent(w))
            if (GetDlgCtrlID(w) == 1148 || GetDlgCtrlID(w) == 1152) return true;
        return false;
    }
    public static void Pick(Process app, string title, string path) {
        var dialog = Wait(app, title, w => Class(w) == "#32770" && Text(w) == title &&
                          Children(w).Any(c => FileNameEdit(c, w)));
        var controls = Children(dialog);
        var edit = controls.First(c => FileNameEdit(c, dialog));
        // Replace the selected filename as a user edit so the modern dialog updates its model.
        // Quoting tells the Save dialog to preserve the requested extension.
        string value = title == "Select Output File" ? "\"" + path + "\"" : path;
        if (SetText(edit, 0x000C, IntPtr.Zero, "", 2, 2000, out _) == IntPtr.Zero ||
            SetText(edit, 0x00C2, (IntPtr)1, value, 2, 2000, out _) == IntPtr.Zero || Text(edit) != value)
            throw new Exception("Could not set the filename in " + title);
        Click(controls.First(c => Class(c) == "Button" && GetDlgCtrlID(c) == 1));
    }
    public static void Confirm(Process app) {
        var box = Wait(app, "patch success message", w => Class(w) == "#32770" &&
                       Children(w).Any(c => Class(c) == "Static" && Text(c) == "The patch was applied successfully!"));
        // MB_OK has only one action. Dismiss the verified result dialog by its window handle.
        if (!PostMessage(box, 0x0010, IntPtr.Zero, IntPtr.Zero)) throw new Exception("Could not dismiss the result dialog");
    }
    public static void Close(Process app) {
        var main = Wait(app, "enabled main window", w => Class(w) == "floatingmunchers" && IsWindowEnabled(w));
        PostMessage(main, 0x0010, IntPtr.Zero, IntPtr.Zero);
        if (!app.WaitForExit(5000) || app.ExitCode != 0) throw new Exception("Flips did not close cleanly");
    }
}
'@

$temp = Join-Path ([IO.Path]::GetTempPath()) ('flips-' + [Guid]::NewGuid().ToString('N'))
$work = Join-Path $temp 'パッチ 検証'
$null = New-Item -ItemType Directory -Path $work
$app = $null
Push-Location $temp
try {
    # Use a fresh executable directory because Flips stores preferences beside its executable.
    $isolatedGui = Join-Path $temp 'FlipsGUI.exe'
    Copy-Item -LiteralPath $gui -Destination $isolatedGui
    [byte[]]$original = (0..255) * 16
    [byte[]]$first = $original.Clone()
    [byte[]]$last = $first.Clone()
    $first[301] = 0xa5
    $last[301] = 0xa5
    $last[1000] = 0x5a
    [IO.File]::WriteAllBytes((Join-Path $temp 'base.nes'), $original)
    [IO.File]::WriteAllBytes((Join-Path $temp 'step.nes'), $first)
    [IO.File]::WriteAllBytes((Join-Path $temp 'last.nes'), $last)
    & $cli --create --ips base.nes step.nes step.ips
    if ($LASTEXITCODE) { throw "CLI IPS fixture creation exited $LASTEXITCODE" }
    & $cli --create --bps step.nes last.nes last.bps
    if ($LASTEXITCODE) { throw "CLI BPS fixture creation exited $LASTEXITCODE" }
    $source = Join-Path $work '原本 入力.nes'
    Copy-Item base.nes $source
    $app = Start-Process -FilePath $isolatedGui -WorkingDirectory $temp -PassThru
    foreach ($test in @(
        @{ patch='step.ips'; name='変更 一.ips'; output='中間 保存.nes'; expected='step.nes' },
        @{ patch='last.bps'; name='変更 二.bps'; output='最終 保存.nes'; expected='last.nes' }
    )) {
        $patch = Join-Path $work $test.name
        $save = Join-Path $work $test.output
        Copy-Item -LiteralPath $test.patch -Destination $patch
        [FlipsDialogs]::Apply($app)
        [FlipsDialogs]::Pick($app, 'Select Patches to Use', $patch)
        [FlipsDialogs]::Pick($app, 'Select File to Patch', $source)
        [FlipsDialogs]::Pick($app, 'Select Output File', $save)
        [FlipsDialogs]::Confirm($app)
        if (!(Test-Path -LiteralPath $save)) {
            $files = (Get-ChildItem -LiteralPath $temp -Recurse -File).FullName
            throw "Expected $save. Test directory contains: $($files -join ', ')"
        }
        if ((Get-FileHash -LiteralPath $save).Hash -ne (Get-FileHash $test.expected).Hash) {
            throw "Output bytes differ for $($test.name)"
        }
        Write-Host "Passed Win32 file selection, save, success dialog and SHA-256 comparison for $($test.name)"
        $source = $save
    }
    [FlipsDialogs]::Close($app)
} finally {
    if ($app -and !$app.HasExited) { $app.Kill(); $app.WaitForExit() }
    Pop-Location
    Remove-Item -LiteralPath $temp -Recurse -Force
}
