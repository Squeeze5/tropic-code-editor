# 🌴 Tropic Code Editor

A modern, uniquely-designed desktop code editor built with Python and CustomTkinter, featuring a distinctive UI that stands out from traditional editors like VSCode.

## ✨ Features

### Unique UI Design
- **Dark Cyberpunk Theme**: Custom color palette with cyan (#00d4ff) and magenta (#ff006e) accents
- **Glassmorphism Effects**: Modern rounded corners and transparent layers
- **Three-Panel Layout**: 
  - Left: File Explorer with icon-based file tree
  - Center: Code editor with syntax highlighting
  - Right: **Fully Integrated Terminal** with real-time output

### Code Editing
- **Syntax Highlighting**: Support for 20+ programming languages including:
  - Python, JavaScript, TypeScript
  - Java, C, C++, C#, Go, Rust
  - HTML, CSS, SQL, JSON, YAML
  - Ruby, PHP, Swift, Kotlin, Lua
  - And many more!
- **Line Numbers**: Synchronized scrolling with the editor
- **Auto-detection**: Language detection based on file extension
- **Custom Theme**: Unique color scheme for syntax elements

### File Management
- **File Explorer**: Browse and open files from the integrated sidebar
- **Tab System**: Work with multiple files simultaneously
- **Quick Actions**: New file, Open folder, Save, and Run with emoji-based buttons

### Integrated Terminal 🚀 (NEW!)
- **Multi-Language Execution**: Run code in 20+ programming languages directly
- **Real-time Output**: See program output as it runs
- **Interactive Programs**: Support for input() and user interaction
- **Command Execution**: Run system commands directly from the terminal
- **Process Control**: Start, stop, and clear terminal output
- **Color-coded Output**: Different colors for output, errors, and info

### Status Bar
- Real-time cursor position (line and column)
- Current language indicator
- File encoding display
- Status messages

## 🚀 Installation

### Requirements
- Python 3.8 or higher
- Windows/Linux/macOS

### Install Dependencies
```bash
pip install customtkinter pillow pygments
```

## 💻 Usage

Run the editor:
```bash
python tropic_editor.py
```

### Keyboard Shortcuts
- `Ctrl+N` - New File
- `Ctrl+O` - Open File
- `Ctrl+S` - Save File
- `Ctrl+Shift+S` - Save As
- `F5` - Run Current File
- `Ctrl+F5` - Stop Running Process
- `Ctrl+L` - Clear Terminal

## 🎨 UI Color Scheme

The Tropic editor features a unique cyberpunk-inspired color palette:

- **Background Primary**: `#0a0f1b` (Deep dark blue)
- **Background Secondary**: `#141b2d` (Dark blue)
- **Background Tertiary**: `#1e2940` (Medium blue)
- **Accent Primary**: `#00d4ff` (Cyan)
- **Accent Secondary**: `#ff006e` (Magenta)
- **Success**: `#00ff88` (Green)
- **Warning**: `#ffaa00` (Orange)
- **Error**: `#ff3366` (Red)

## 🔧 Customization

You can customize the editor by modifying the `colors` dictionary in `tropic_editor.py`:

```python
self.colors = {
    'bg_primary': '#0a0f1b',
    'bg_secondary': '#141b2d',
    # ... customize your colors here
}
```

## 🎯 Supported Languages for Execution

The integrated terminal can execute code in the following languages:
- **Python** (.py)
- **JavaScript/Node.js** (.js)
- **TypeScript** (.ts) - requires ts-node
- **Java** (.java) - auto-compile and run
- **C** (.c) - auto-compile with gcc
- **C++** (.cpp) - auto-compile with g++
- **C#** (.cs) - requires .NET
- **Go** (.go)
- **Rust** (.rs) - requires cargo
- **Ruby** (.rb)
- **PHP** (.php)
- **Swift** (.swift)
- **Kotlin** (.kt)
- **R** (.r)
- **Perl** (.pl)
- **Lua** (.lua)
- **Julia** (.jl)
- **Dart** (.dart)
- **Shell Scripts** (.sh, .bat, .ps1)
- And more!

## 🛠️ Planned Features

- [x] ~~Integrated terminal with full functionality~~ ✅
- [ ] Git integration
- [ ] Plugin system
- [ ] Multiple themes
- [ ] Code completion
- [ ] Find and replace
- [ ] Split view editing
- [ ] Minimap
- [ ] Code folding
- [ ] Bracket matching
- [ ] Auto-indentation

## 📝 License

MIT License - Feel free to use and modify!

## 🤝 Contributing

Contributions are welcome! Feel free to submit issues and enhancement requests.

---

**Tropic Code Editor** - A fresh take on code editing with a unique visual identity 🌴✨