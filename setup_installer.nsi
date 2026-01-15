; setup_installer.nsi - Windows installer
!include "MUI2.nsh"

Name "Offline Medical Triage Agent"
OutFile "OfflineTriageAgent_Setup.exe"
InstallDir "$PROGRAMFILES\OfflineTriageAgent"
RequestExecutionLevel admin

!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES

!insertmacro MUI_LANGUAGE "English"

Section "Main"
    SetOutPath "$INSTDIR"
    
    ; Copy application files
    File "dist\OfflineTriageAgent.exe"
    File /r "models"
    File /r "data"
    
    ; Create shortcuts
    CreateDirectory "$SMPROGRAMS\Offline Triage Agent"
    CreateShortcut "$SMPROGRAMS\Offline Triage Agent\Triage Agent.lnk" "$INSTDIR\OfflineTriageAgent.exe"
    CreateShortcut "$DESKTOP\Offline Triage Agent.lnk" "$INSTDIR\OfflineTriageAgent.exe"
    
    ; Write registry for uninstall
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\OfflineTriageAgent" \
        "DisplayName" "Offline Medical Triage Agent"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\OfflineTriageAgent" \
        "UninstallString" "$INSTDIR\uninstall.exe"
    
    WriteUninstaller "$INSTDIR\uninstall.exe"
SectionEnd