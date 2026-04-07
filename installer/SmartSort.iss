#define MyAppName "SmartSort"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "Shaheer Ahmed"
#define MyAppExeName "SmartSort.exe"

[Setup]
AppId={{A7B8C9D0-E1F2-4A5B-8C9D-0E1F2A3B4C5D}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={commonpf}\{#MyAppName}
DefaultGroupName={#MyAppName}
OutputDir=..\installer_output
OutputBaseFilename=SmartSort-Setup-{#MyAppVersion}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=admin
PrivilegesRequiredOverridesAllowed=dialog

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "..\dist\SmartSort\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent

[Code]
function GetInstalledVersion(var InstalledVersion: string): Boolean;
var
	UninstallKey: string;
begin
	Result := False;
	InstalledVersion := '';
	UninstallKey := 'Software\Microsoft\Windows\CurrentVersion\Uninstall\{A7B8C9D0-E1F2-4A5B-8C9D-0E1F2A3B4C5D}_is1';

	if RegQueryStringValue(HKEY_LOCAL_MACHINE, UninstallKey, 'DisplayVersion', InstalledVersion) then
	begin
		Result := True;
		exit;
	end;

	if RegQueryStringValue(HKEY_CURRENT_USER, UninstallKey, 'DisplayVersion', InstalledVersion) then
	begin
		Result := True;
		exit;
	end;
end;

function ParseVersionPart(const VersionText: string; var Index: Integer): Integer;
var
	PartText: string;
begin
	PartText := '';

	while (Index <= Length(VersionText)) and (VersionText[Index] <> '.') do
	begin
		if (VersionText[Index] >= '0') and (VersionText[Index] <= '9') then
			PartText := PartText + VersionText[Index];
		Index := Index + 1;
	end;

	if (Index <= Length(VersionText)) and (VersionText[Index] = '.') then
		Index := Index + 1;

	if PartText = '' then
		Result := 0
	else
		Result := StrToIntDef(PartText, 0);
end;

function CompareVersions(const LeftVersion, RightVersion: string): Integer;
var
	LeftIndex, RightIndex: Integer;
	LeftPart, RightPart: Integer;
	i: Integer;
begin
	LeftIndex := 1;
	RightIndex := 1;

	for i := 0 to 3 do
	begin
		LeftPart := ParseVersionPart(LeftVersion, LeftIndex);
		RightPart := ParseVersionPart(RightVersion, RightIndex);

		if LeftPart > RightPart then
		begin
			Result := 1;
			exit;
		end;

		if LeftPart < RightPart then
		begin
			Result := -1;
			exit;
		end;
	end;

	Result := 0;
end;

function InitializeSetup(): Boolean;
var
	InstalledVersion: string;
	PromptText: string;
	VersionCompare: Integer;
begin
	Result := True;

	if not GetInstalledVersion(InstalledVersion) then
		exit;

	VersionCompare := CompareVersions('{#MyAppVersion}', InstalledVersion);

	if VersionCompare > 0 then
		PromptText :=
			'{#MyAppName} is already installed (current version: ' + InstalledVersion + ').' + #13#10#13#10 +
			'This installer contains a newer version (' + '{#MyAppVersion}' + ').' + #13#10 +
			'Do you want to upgrade now?'
	else if VersionCompare = 0 then
		PromptText :=
			'{#MyAppName} version ' + InstalledVersion + ' is already installed.' + #13#10#13#10 +
			'Do you want to reinstall this version?'
	else
		PromptText :=
			'{#MyAppName} is already installed (current version: ' + InstalledVersion + ').' + #13#10#13#10 +
			'This installer contains an older version (' + '{#MyAppVersion}' + ').' + #13#10 +
			'Do you want to continue and reinstall/downgrade?';

	if MsgBox(PromptText, mbConfirmation, MB_YESNO or MB_DEFBUTTON2) <> IDYES then
		Result := False;
end;
