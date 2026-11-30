Add-Type @"
using System; using System.Runtime.InteropServices;
public class FG { [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
 [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint p);
 [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
 [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
 [DllImport("user32.dll")] public static extern void keybd_event(byte k, byte s, uint f, UIntPtr e); }
"@
$u = Get-Process UnrealEditor
if ($args[0] -eq 'set') { [FG]::keybd_event(0x12,0,0,[UIntPtr]::Zero); [FG]::ShowWindow($u.MainWindowHandle, 9) | Out-Null; [FG]::SetForegroundWindow($u.MainWindowHandle) | Out-Null; [FG]::keybd_event(0x12,0,2,[UIntPtr]::Zero) }
$h = [FG]::GetForegroundWindow(); $p = 0; [FG]::GetWindowThreadProcessId($h, [ref]$p) | Out-Null
(Get-Process -Id $p).ProcessName
