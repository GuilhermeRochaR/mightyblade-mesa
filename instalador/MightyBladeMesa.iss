; Instalador da Mesa de Mighty Blade (Inno Setup 6).
; Não compile à mão: use  py -3.12 instalador\compilar.py  (ele monta a pasta build\app a partir do git).

#ifndef AppVersao
  #define AppVersao "1.0"
#endif

[Setup]
SetupIconFile=..\ferramentas\icone.ico
AppId={{B2815C32-35FB-441F-BB5B-ADE55F549A01}
AppName=Mighty Blade - Mesa
AppVersion={#AppVersao}
AppPublisher=Mesa de Mighty Blade
DefaultDirName={localappdata}\MightyBladeMesa
DisableDirPage=no
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputDir=saida
OutputBaseFilename=MightyBladeMesa-Instalador
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
UninstallDisplayName=Mighty Blade - Mesa
UsePreviousTasks=yes

[Languages]
Name: "pt"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Messages]
pt.WelcomeLabel2=Isto vai instalar a Mesa de Mighty Blade no seu computador.%n%nO Narrador é o Claude Code: você vai precisar de uma conta do Claude (ou de uma chave da DeepSeek).%n%nO instalador também baixa o que faltar: Python 3.12, Git e Claude Code. Depois de instalada, a mesa se atualiza sozinha toda vez que você abrir.

[Tasks]
Name: "modelos"; Description: "Baixar agora os modelos de IA local (pode levar bastante tempo)"; GroupDescription: "Modelos de IA local — se preferir, baixe depois pela engrenagem (⚙) da mesa:"; Flags: unchecked
Name: "modelos\kokoro"; Description: "Voz do Narrador — Kokoro (~1 GB, roda em qualquer PC)"
Name: "modelos\whisper"; Description: "Microfone — Whisper (~1 a 3 GB, fale em vez de digitar)"
Name: "modelos\chatterbox"; Description: "Voz natural — Chatterbox (~6 GB, só com placa de vídeo NVIDIA)"; Flags: unchecked
Name: "desktopicon"; Description: "Criar atalho na Área de Trabalho"; GroupDescription: "Atalhos:"

[Files]
Source: "build\app\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion
; O livro (opcional) vem do PC do jogador, escolhido na página "Livro de regras".
Source: "{code:LivroPdf}"; DestDir: "{app}\regras"; DestName: "livro.pdf"; Flags: external skipifsourcedoesntexist ignoreversion; Check: TemArquivo(0)
Source: "{code:LivroTxt}"; DestDir: "{app}\regras"; DestName: "livro.txt"; Flags: external skipifsourcedoesntexist ignoreversion; Check: TemArquivo(1)

[Icons]
Name: "{userprograms}\Mighty Blade"; Filename: "{app}\Iniciar.bat"; WorkingDir: "{app}"; IconFilename: "{app}\ferramentas\icone.ico"
Name: "{userprograms}\Mighty Blade - Entrar no Claude"; Filename: "{app}\Entrar no Claude.bat"; WorkingDir: "{app}"
Name: "{userprograms}\Mighty Blade - Pasta da mesa"; Filename: "{app}"
Name: "{userprograms}\Desinstalar Mighty Blade - Mesa"; Filename: "{uninstallexe}"
Name: "{userdesktop}\Mighty Blade"; Filename: "{app}\Iniciar.bat"; WorkingDir: "{app}"; IconFilename: "{app}\ferramentas\icone.ico"; Tasks: desktopicon

[Run]
Filename: "powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -File ""{app}\instalador\instalar.ps1"" -Modelos ""{code:ModelosEscolhidos}"""; WorkingDir: "{app}"; StatusMsg: "Configurando a mesa (Python, Git, Claude Code, pacotes)... acompanhe na janela azul."; Flags: waituntilterminated
Filename: "{app}\Entrar no Claude.bat"; WorkingDir: "{app}"; Description: "Entrar na conta do Claude agora (necessário na primeira vez)"; Flags: postinstall shellexec nowait skipifsilent
Filename: "{app}\Iniciar.bat"; WorkingDir: "{app}"; Description: "Abrir a mesa"; Flags: postinstall shellexec nowait skipifsilent unchecked

[UninstallDelete]
Type: filesandordirs; Name: "{app}\ferramentas\.venv-chatterbox"
Type: filesandordirs; Name: "{app}\ferramentas\__pycache__"
Type: filesandordirs; Name: "{app}\.instalacao"

[Code]
var
  PaginaLivro: TInputFileWizardPage;

procedure InitializeWizard;
begin
  PaginaLivro := CreateInputFilePage(wpSelectTasks,
    'Livro de regras (opcional)',
    'O Mestre (o Narrador) consulta o Guia Básico de Mighty Blade (3ª edição) para aplicar as regras.',
    'O livro não vem junto com a mesa (tem direitos autorais). Se você tem o PDF, indique abaixo. '
    + 'Se também tiver o livro.txt (o texto com as páginas marcadas), indique também; '
    + 'sem ele, a mesa gera o livro.txt a partir do PDF na primeira vez que abrir. '
    + 'Pode deixar em branco e copiar depois para a pasta "regras" da mesa.');
  PaginaLivro.Add('Livro em PDF (livro.pdf):', 'PDF (*.pdf)|*.pdf|Todos os arquivos|*.*', '.pdf');
  PaginaLivro.Add('Texto do livro (livro.txt), se tiver:', 'Texto (*.txt)|*.txt|Todos os arquivos|*.*', '.txt');
end;

function LivroPdf(Param: String): String;
begin
  Result := PaginaLivro.Values[0];
end;

function LivroTxt(Param: String): String;
begin
  Result := PaginaLivro.Values[1];
end;

function TemArquivo(Indice: Integer): Boolean;
begin
  Result := (Trim(PaginaLivro.Values[Indice]) <> '') and FileExists(PaginaLivro.Values[Indice]);
end;

function ModelosEscolhidos(Param: String): String;
begin
  Result := '';
  if WizardIsTaskSelected('modelos\kokoro') then Result := Result + 'kokoro,';
  if WizardIsTaskSelected('modelos\whisper') then Result := Result + 'whisper,';
  if WizardIsTaskSelected('modelos\chatterbox') then Result := Result + 'chatterbox,';
end;
