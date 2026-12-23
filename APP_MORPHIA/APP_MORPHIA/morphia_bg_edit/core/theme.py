
DARK = r"""
QWidget { background: transparent; color:#F8F3FF; font-family:'Inter','Segoe UI'; font-size:13px; }
QMainWindow { background:#160D35; }
QFrame#Nav { background:transparent; border:1px solid rgba(202,164,255,150); border-radius:22px; }
QFrame#Panel, QFrame#Stat { background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 rgba(126,67,191,190),stop:0.55 rgba(64,43,122,205),stop:1 rgba(38,30,91,220)); border:1px solid rgba(218,176,255,170); border-radius:20px; }
QFrame#Stat[accent="cyan"] { background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 rgba(37,153,199,200),stop:1 rgba(48,66,151,220)); border:1px solid rgba(103,232,249,190); }
QLabel#Brand { color:#FFFFFF; font-family:'Cormorant Garamond','Georgia',serif; font-size:28px; font-weight:700; letter-spacing:2px; }
QLabel#Tagline { color:#D7C4FF; font-size:10px; letter-spacing:1px; }
QLabel#PageTitle { color:#FFFFFF; font-size:27px; font-weight:850; }
QLabel#Muted { color:#D8C9F3; }
QLabel#Metric { color:#FFFFFF; font-size:31px; font-weight:900; }
QLabel#CardTitle { color:#FFFFFF; font-size:15px; font-weight:800; }
QPushButton, QToolButton { background:rgba(120,72,190,205); color:#FFFFFF; border:1px solid rgba(207,168,255,160); border-radius:12px; padding:9px 13px; }
QPushButton:hover, QToolButton:hover { background:rgba(170,91,245,235); border:1px solid #F0ABFC; }
QPushButton:pressed { background:#7C3AED; }
QPushButton#Primary { background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #A855F7,stop:1 #E879F9); border:1px solid #E9B8FF; color:white; font-weight:850; padding:11px 18px; }
QPushButton#Danger { background:#6C244D; border:1px solid #F472B6; }
QLineEdit,QTextEdit,QComboBox,QDateEdit,QTimeEdit { background:rgba(27,17,62,220); color:#FFFFFF; border:1px solid rgba(192,132,252,165); border-radius:11px; padding:9px; selection-background-color:#A855F7; }
QLineEdit:focus,QTextEdit:focus,QComboBox:focus { border:1px solid #F0ABFC; }
QComboBox QAbstractItemView { background:#2A1B58; color:#FFFFFF; selection-background-color:#8B5CF6; }
QTableWidget,QListWidget { background:transparent; alternate-background-color:transparent; color:#F8F3FF; border:0; border-radius:12px; gridline-color:transparent; selection-background-color:rgba(168,85,247,90); }
QTableWidget::item { background:transparent; border:0; border-bottom:1px solid rgba(216,180,254,55); padding:7px 8px; }
QTableWidget::item:selected { background:rgba(168,85,247,100); color:#FFFFFF; }
QTableWidget::item:focus { border:0; outline:0; }
QHeaderView { background:transparent; border:0; }
QHeaderView::section { background:transparent; color:#F4E9FF; padding:10px 8px; border:0; border-bottom:1px solid rgba(216,180,254,120); font-weight:800; }
QTableCornerButton::section { background:transparent; border:0; }
QListWidget#ChatRoomList { background:transparent; border:0; }
QListWidget#ChatRoomList::item { background:transparent; border:0; padding:2px; }
QListWidget#ChatMessages { background:transparent; border:0; }
QTabWidget::pane { background:rgba(35,24,75,205); border:1px solid rgba(192,132,252,125); border-radius:14px; }
QTabBar::tab { background:rgba(70,47,116,240); color:#EBDFFF; padding:10px 17px; margin-right:4px; border-radius:9px; }
QTabBar::tab:selected { background:#A855F7; color:white; }
QScrollArea { background:transparent; border:0; }
QScrollBar:vertical { background:rgba(31,20,68,180); width:11px; margin:4px 2px; border-radius:5px; }
QScrollBar::handle:vertical { background:qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #C084FC,stop:1 #67E8F9); min-height:32px; border-radius:5px; }
QScrollBar::handle:vertical:hover { background:#E879F9; }
QScrollBar:horizontal { background:rgba(31,20,68,180); height:11px; margin:2px 4px; border-radius:5px; }
QScrollBar::handle:horizontal { background:#A855F7; min-width:32px; border-radius:5px; }
QProgressBar { background:rgba(27,17,62,210); border:1px solid rgba(192,132,252,120); border-radius:7px; height:10px; text-align:center; }
QProgressBar::chunk { background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #A855F7,stop:0.55 #E879F9,stop:1 #67E8F9); border-radius:7px; }
QCheckBox { color:#F0E7FF; spacing:7px; }
QMenu { background:#2A1B58; color:white; border:1px solid #C084FC; padding:6px; }
QMenu::item { padding:8px 22px; border-radius:6px; }
QMenu::item:selected { background:#8B5CF6; }
QToolTip { background:#2A1B58; color:white; border:1px solid #C084FC; padding:5px; }
QPushButton#NavItem { background:transparent; border:0; border-radius:13px; }
QPushButton#NavItem:hover { background:transparent; border:0; color:#F0ABFC; }
"""
LIGHT = r"""
QWidget { background:transparent; color:#29204B; font-family:'Inter','Segoe UI'; font-size:13px; }
QMainWindow { background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #F5F0FF,stop:0.55 #EDE7FF,stop:1 #EAFBFF); }
QFrame#Nav { background:transparent; border:1px solid #DCC8FF; border-radius:22px; }
QFrame#Panel,QFrame#Stat { background:rgba(255,255,255,218); border:1px solid #D7C2FA; border-radius:20px; }
QLabel#Brand { color:#34215D; font-family:'Cormorant Garamond','Georgia',serif; font-size:28px; font-weight:700; letter-spacing:2px; }
QLabel#Tagline,QLabel#Muted { color:#75658F; }
QLabel#PageTitle { color:#30204F; font-size:27px; font-weight:850; }
QLabel#Metric { color:#7C3AED; font-size:31px; font-weight:900; }
QLabel#CardTitle { color:#39235E; font-size:15px; font-weight:800; }
QPushButton,QToolButton { background:#F1E9FF; color:#39265F; border:1px solid #D7C2FA; border-radius:12px; padding:9px 13px; }
QPushButton:hover,QToolButton:hover { background:#E6D5FF; border:1px solid #B77AF6; }
QPushButton#Primary { background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #A855F7,stop:1 #E879F9); border:0; color:white; font-weight:850; padding:11px 18px; }
QPushButton#Danger { background:#FCE7F3; border:1px solid #F9A8D4; color:#9D174D; }
QLineEdit,QTextEdit,QComboBox,QDateEdit,QTimeEdit { background:rgba(255,255,255,230); color:#30204F; border:1px solid #D7C2FA; border-radius:11px; padding:9px; selection-background-color:#C084FC; }
QLineEdit:focus,QTextEdit:focus,QComboBox:focus { border:1px solid #A855F7; }
QComboBox QAbstractItemView { background:#FFFFFF; color:#30204F; selection-background-color:#E9D5FF; }
QTableWidget,QListWidget { background:transparent; alternate-background-color:transparent; color:#30204F; border:0; border-radius:12px; gridline-color:transparent; selection-background-color:rgba(192,132,252,75); }
QTableWidget::item { background:transparent; border:0; border-bottom:1px solid rgba(216,180,254,55); padding:7px 8px; }
QTableWidget::item:selected { background:rgba(192,132,252,90); color:#30204F; }
QTableWidget::item:focus { border:0; outline:0; }
QHeaderView { background:transparent; border:0; }
QHeaderView::section { background:transparent; color:#49336F; padding:10px 8px; border:0; border-bottom:1px solid rgba(124,58,237,95); font-weight:800; }
QTableCornerButton::section { background:transparent; border:0; }
QListWidget#ChatRoomList { background:transparent; border:0; }
QListWidget#ChatRoomList::item { background:transparent; border:0; padding:2px; }
QListWidget#ChatMessages { background:transparent; border:0; }
QTabWidget::pane { background:rgba(255,255,255,210); border:1px solid #D7C2FA; border-radius:14px; }
QTabBar::tab { background:#F1E9FF; color:#49336F; padding:10px 17px; margin-right:4px; border-radius:9px; }
QTabBar::tab:selected { background:#A855F7; color:white; }
QScrollArea { background:transparent; border:0; }
QScrollBar:vertical { background:#EEE5FA; width:11px; margin:4px 2px; border-radius:5px; }
QScrollBar::handle:vertical { background:qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #C084FC,stop:1 #67E8F9); min-height:32px; border-radius:5px; }
QProgressBar { background:#F2EAFE; border:1px solid #D7C2FA; border-radius:7px; height:10px; }
QProgressBar::chunk { background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #A855F7,stop:0.55 #E879F9,stop:1 #67E8F9); border-radius:7px; }
QCheckBox { color:#49336F; spacing:7px; }
QMenu { background:white; color:#30204F; border:1px solid #D7C2FA; padding:6px; }
QMenu::item { padding:8px 22px; border-radius:6px; }
QMenu::item:selected { background:#E9D5FF; }
QToolTip { background:#FFFFFF; color:#30204F; border:1px solid #C084FC; padding:5px; }
QPushButton#NavItem { background:transparent; border:0; border-radius:13px; }
QPushButton#NavItem:hover { background:transparent; border:0; color:#A855F7; }
QFrame#ChatRoomsPanel, QFrame#ChatConversationPanel { min-height:460px; }
QListWidget#ChatRoomList, QListWidget#ChatMessages { background:transparent; border:0; }
QListWidget#ChatRoomList::item, QListWidget#ChatMessages::item { background:transparent; border:0; padding:3px; }
QTextEdit#ChatComposer { border-radius:12px; padding:9px; }

"""

