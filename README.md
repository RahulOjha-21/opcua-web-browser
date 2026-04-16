# OPC UA Tree Browser

A professional, modern web application for browsing, reading, and writing OPC UA server nodes with an intuitive tree-based interface.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.7+-blue.svg)
![Flask](https://img.shields.io/badge/flask-2.0+-green.svg)

## ✨ Features

- **🌲 Interactive Tree Browser** - Navigate OPC UA server nodes with an expandable tree view
- **📖 Read Operations** - Real-time reading of node values and attributes
- **✍️ Write Operations** - Update tag values directly from the UI
- **⚙️ Dynamic Configuration** - Change OPC UA endpoint without restarting the application
- **🎨 Modern UI** - Responsive design with dark mode support
- **📊 Tag Details** - View comprehensive node information including data types and metadata
- **📜 History & Export** - Access historical data and export capabilities
- **📝 Logging** - Comprehensive application logging for debugging and monitoring

## 🚀 Quick Start

### Prerequisites

- Python 3.7 or higher
- pip package manager

### Installation

1. **Clone the repository**
```bash
   git clone https://github.com/yourusername/opcua-tree-browser.git
   cd opcua-tree-browser
```

2. **Install dependencies**
```bash
   pip install -r requirements.txt
```

3. **Run the application**
```bash
   python main.py
```

4. **Access the application**
   
   Open your web browser and navigate to:

## 📋 Requirements

```txt
flask>=2.0.0
opcua>=0.98.13
```

## ⚙️ Configuration

### Default OPC UA Endpoint

The default OPC UA server endpoint can be configured in `main.py`:

```python
OPC_URL = "opc.tcp://localhost:4840"
```

### Runtime Configuration

You can also change the OPC UA endpoint directly from the web UI without restarting the application:

1. Click on the settings/configuration icon
2. Enter the new endpoint URL
3. Click "Connect"

## 📖 Usage

### Browsing Nodes

1. Connect to your OPC UA server using the endpoint configuration
2. Navigate through the node tree by clicking on expandable nodes
3. Click on any node to view its details

### Reading Values

- Node values are displayed automatically when selected
- Use the refresh button to update values in real-time

### Writing Values

1. Select a writable node
2. Enter the new value in the input field
3. Click "Write" to update the node value

## 📁 Project Structure

opcua-tree-browser/
├── main.py              # Flask application and OPC UA logic
├── requirements.txt     # Python dependencies
├── README.md           # Project documentation
├── app.log             # Application logs (generated)
├── templates/          # HTML templates
│   └── index.html      # Main UI template
## 🔍 Logging

Application logs are written to `app.log` in the project directory. The log file includes:

- Connection events
- Read/write operations
- Error messages and stack traces
- Server browsing activities

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request. For major changes:

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 🐛 Known Issues

- Large node trees may take time to load initially
- Some OPC UA servers may require authentication (to be implemented)

## 🛣️ Roadmap

- [ ] Authentication support (username/password)
- [ ] Certificate-based security
- [ ] Advanced filtering and search
- [ ] Data visualization and charting
- [ ] Subscription and monitoring support
- [ ] Multi-language support
- [ ] Docker containerization

## 📄 License

This project is licensed under the MIT License - see below for details:

MIT License
Copyright (c) 2024
Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:
The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.


## 👥 Authors

- Rahul Ojha - Initial work

## 🙏 Acknowledgments

- Built with [Flask](https://flask.palletsprojects.com/)
- OPC UA functionality powered by [python-opcua](https://github.com/FreeOpcUa/python-opcua)
