Unicode true
!include "MUI2.nsh"
!include "x64.nsh"
Name "GroundSurf Hydro 0.1.92"
OutFile "${OUTPUT}"
InstallDir "$LOCALAPPDATA\GroundSurf\Hydro Desktop"
RequestExecutionLevel user
SetCompressor zlib
VIProductVersion "0.1.92.0"
VIAddVersionKey "ProductName" "GroundSurf Hydro"
VIAddVersionKey "FileDescription" "Offline groundwater modelling evaluation"
VIAddVersionKey "CompanyName" "GroundSurf"
VIAddVersionKey "FileVersion" "0.1.92"
VIAddVersionKey "LegalCopyright" "GroundSurf"
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"
Function .onInit
  ${IfNot} ${RunningX64}
    MessageBox MB_ICONSTOP "This evaluation requires Windows x64."
    Abort
  ${EndIf}
  IfFileExists "$INSTDIR\*.*" 0 done
  IfFileExists "$INSTDIR\GroundSurf-Hydro.marker" done
  MessageBox MB_ICONSTOP "The target folder is not a recognised GroundSurf Hydro installation."
  Abort
  done:
FunctionEnd
Section "GroundSurf Hydro" Core
  SetShellVarContext current
  SetOutPath "$INSTDIR"
  File /r "${STAGE}/*"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  CreateDirectory "$SMPROGRAMS\GroundSurf Hydro"
  CreateShortCut "$SMPROGRAMS\GroundSurf Hydro\GroundSurf Hydro.lnk" "$INSTDIR\python\pythonw.exe" '-I "$INSTDIR\launcher.py"'
  CreateShortCut "$SMPROGRAMS\GroundSurf Hydro\Uninstall.lnk" "$INSTDIR\Uninstall.exe"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\GroundSurfHydro" "DisplayName" "GroundSurf Hydro 0.1.92"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\GroundSurfHydro" "UninstallString" '$\"$INSTDIR\Uninstall.exe$\"'
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\GroundSurfHydro" "Publisher" "GroundSurf"
SectionEnd
Section "Uninstall"
  SetShellVarContext current
  Delete "$SMPROGRAMS\GroundSurf Hydro\GroundSurf Hydro.lnk"
  Delete "$SMPROGRAMS\GroundSurf Hydro\Uninstall.lnk"
  RMDir "$SMPROGRAMS\GroundSurf Hydro"
  !include "${UNINSTALL_LIST}"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir "$INSTDIR"
  DeleteRegKey HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\GroundSurfHydro"
SectionEnd
