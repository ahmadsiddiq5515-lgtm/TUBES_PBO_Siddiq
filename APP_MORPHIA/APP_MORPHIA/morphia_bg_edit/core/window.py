import os, shutil, csv
from PIL import Image, ImageDraw
from datetime import date
from PySide6.QtCore import Qt, QDate, QTimer, QSize, QUrl
from PySide6.QtGui import QPixmap, QAction, QShortcut, QKeySequence, QPainter, QPainterPath, QRegion, QDesktopServices
from PySide6.QtWidgets import *
from database.db import query, insert
from services.auth import login, register
from core.theme import DARK, LIGHT
from brand_font import apply_brand_font
from brand_logo import get_brand_logo





class RoundedWallpaper(QWidget):
    """Paint a wallpaper clipped to a rounded rectangle, including the pixmap edges."""
    def __init__(self, parent=None, radius=22):
        super().__init__(parent)
        self._pixmap=QPixmap()
        self._radius=radius
        self.setAttribute(Qt.WA_TranslucentBackground, True)

    def setPixmap(self, pixmap):
        self._pixmap=pixmap
        self.update()

    def paintEvent(self, event):
        if self._pixmap.isNull():
            return
        painter=QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)
        painter.setRenderHint(QPainter.SmoothPixmapTransform, True)
        path=QPainterPath()
        rect=self.rect().adjusted(0.5,0.5,-0.5,-0.5)
        path.addRoundedRect(rect, self._radius, self._radius)
        painter.setClipPath(path)
        scaled=self._pixmap.scaled(self.size(), Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
        x=(scaled.width()-self.width())//2
        y=(scaled.height()-self.height())//2
        painter.drawPixmap(0,0,scaled,x,y,self.width(),self.height())
        painter.end()

class ImageBackdrop(QWidget):
    """Image background wrapper; each screen may provide its own wallpaper."""
    def __init__(self, content, background_path=None, parent=None):
        super().__init__(parent)
        stack=QStackedLayout(self)
        stack.setStackingMode(QStackedLayout.StackAll)
        self.wall=QLabel()
        base_dir=os.path.dirname(os.path.dirname(__file__))
        if background_path is None:
            background_path=os.path.join('assets','backgrounds','morphia_glass_wallpaper.png')
        if not os.path.isabs(background_path):
            background_path=os.path.join(base_dir,background_path)
        self.background_path = background_path
        self.wall.setPixmap(QPixmap(background_path))
        self.wall.setScaledContents(True)
        self.wall.setStyleSheet('background:transparent;')
        content.setStyleSheet(content.styleSheet() + ' QWidget { background: transparent; }')
        stack.addWidget(self.wall)
        stack.addWidget(content)
        stack.setCurrentWidget(content)

    def set_background(self, background_path):
        base_dir=os.path.dirname(os.path.dirname(__file__))
        if not os.path.isabs(background_path):
            background_path=os.path.join(base_dir,background_path)
        self.background_path=background_path
        self.wall.setPixmap(QPixmap(background_path))

class SelectableTable(QTableWidget):
    """Table yang memastikan klik mouse memilih baris secara eksplisit."""
    def mousePressEvent(self, event):
        super().mousePressEvent(event)
        idx = self.indexAt(event.position().toPoint())
        if idx.isValid():
            self.setCurrentCell(idx.row(), idx.column())
            self.selectRow(idx.row())
            self.setFocus(Qt.MouseFocusReason)

class RoundedPageStack(QStackedWidget):
    """Clip page content to the same soft rounded silhouette as account panels."""
    def resizeEvent(self, event):
        super().resizeEvent(event)
        path=QPainterPath()
        path.addRoundedRect(self.rect(), 22, 22)
        self.setMask(QRegion(path.toFillPolygon().toPolygon()))


class MorphiaWindow(QMainWindow):
    def __init__(self, app):
        super().__init__(); self.app=app; self.user=None; self.theme='dark'; self.pages={}; self._selected_ids={}
        self.setWindowTitle('MORPHIA | Transform Ideas Into Achievements'); self.resize(1440,900); self.setMinimumSize(1120,720)
        self.setStyleSheet(DARK); self.show_splash()

    def panel(self):
        f=QFrame(); f.setObjectName('Panel'); l=QVBoxLayout(f); l.setContentsMargins(18,16,18,16); l.setSpacing(10); return f,l
    def label(self,s,obj=None):
        x=QLabel(s)
        if obj: x.setObjectName(obj)
        return x
    def show_splash(self):
        content=QWidget(); layout=QVBoxLayout(content)
        layout.setAlignment(Qt.AlignCenter); layout.setContentsMargins(40,40,40,40)
        card,inner=self.panel(); card.setMaximumWidth(560); card.setMinimumHeight(390)
        inner.setAlignment(Qt.AlignCenter)
        logo=QLabel(); pix=get_brand_logo(155,125)
        if not pix.isNull(): logo.setPixmap(pix)
        logo.setAlignment(Qt.AlignCenter); inner.addWidget(logo)
        brand=self.label('M O R P H I A','Brand'); apply_brand_font(brand, 34); inner.addWidget(brand,alignment=Qt.AlignCenter)
        inner.addWidget(self.label('Ubah Ide Menjadi Pencapaian','Tagline'),alignment=Qt.AlignCenter)
        inner.addSpacing(18)
        inner.addWidget(self.label('Memuat aplikasi MORPHIA...','PageTitle'),alignment=Qt.AlignCenter)
        bar=QProgressBar(); bar.setRange(0,100); bar.setValue(0); bar.setTextVisible(False)
        bar.setFixedHeight(10); bar.setMaximumWidth(360); inner.addWidget(bar,alignment=Qt.AlignCenter)
        inner.addWidget(self.label('Menyiapkan ruang kerja kolaboratif','Muted'),alignment=Qt.AlignCenter)
        layout.addWidget(card,alignment=Qt.AlignCenter)
        self.setCentralWidget(ImageBackdrop(content, 'assets/backgrounds/morphia_loading_background.png'))
        self._splash_value=0
        self._splash_timer=QTimer(self); self._splash_timer.setInterval(22)
        def advance():
            self._splash_value=min(100,self._splash_value+3)
            bar.setValue(self._splash_value)
            if self._splash_value>=100:
                self._splash_timer.stop(); self.show_login()
        self._splash_timer.timeout.connect(advance); self._splash_timer.start()

    def show_login(self):
        w=QWidget(); outer=QVBoxLayout(w); outer.setAlignment(Qt.AlignCenter)
        card,lay=self.panel(); card.setMaximumWidth(520)
        logo=QLabel(); p=get_brand_logo(170,115)
        if not p.isNull(): logo.setPixmap(p)
        logo.setAlignment(Qt.AlignCenter); lay.addWidget(logo)
        brand=self.label('M O R P H I A','Brand'); apply_brand_font(brand, 34); lay.addWidget(brand,alignment=Qt.AlignCenter)
        lay.addWidget(self.label('UBAH IDE MENJADI PENCAPAIAN','Tagline'),alignment=Qt.AlignCenter)
        lay.addSpacing(14)
        welcome=self.label('WELCOME','PageTitle')
        welcome.setWordWrap(True)
        welcome.setAlignment(Qt.AlignCenter)
        welcome.setMaximumWidth(470)
        welcome.setMinimumWidth(0)
        welcome.setStyleSheet('font-size:24px; font-weight:850; color:#FFFFFF;')
        lay.addWidget(welcome, alignment=Qt.AlignCenter)
        self.login_id=QLineEdit(); self.login_id.setPlaceholderText('Email atau nama pengguna')
        self.login_pw=QLineEdit(); self.login_pw.setPlaceholderText('Kata sandi'); self.login_pw.setEchoMode(QLineEdit.Password)
        lay.addWidget(self.login_id); lay.addWidget(self.login_pw)
        show=QCheckBox('Tampilkan kata sandi'); show.toggled.connect(lambda v:self.login_pw.setEchoMode(QLineEdit.Normal if v else QLineEdit.Password)); lay.addWidget(show)
        b=QPushButton('MASUK'); b.setObjectName('Primary'); b.clicked.connect(self.do_login); lay.addWidget(b)
        signup=QPushButton('Buat akun baru'); signup.clicked.connect(self.show_signup_page); lay.addWidget(signup)
        forgot=QPushButton('Lupa Kata Sandi?'); forgot.setFlat(True); forgot.clicked.connect(self.show_forgot_password_page); lay.addWidget(forgot,alignment=Qt.AlignCenter)
        note=self.label('Basis data MySQL • Ruang kerja kolaboratif • Masuk aman','Muted'); lay.addWidget(note,alignment=Qt.AlignCenter)
        outer.addWidget(card); self.setCentralWidget(ImageBackdrop(w, 'assets/backgrounds/morphia_login_background.png'))
        self.login_pw.returnPressed.connect(self.do_login)

    def auth_page_shell(self, title, subtitle):
        page=QWidget()
        outer=QVBoxLayout(page)
        outer.setAlignment(Qt.AlignCenter)
        outer.setContentsMargins(28,24,28,24)
        card,lay=self.panel()
        card.setMaximumWidth(560)
        card.setMinimumWidth(480)
        logo=QLabel()
        pix=get_brand_logo(105,78)
        if not pix.isNull():
            logo.setPixmap(pix)
        logo.setAlignment(Qt.AlignCenter)
        lay.addWidget(logo)
        brand=self.label('M O R P H I A','Brand')
        apply_brand_font(brand,32)
        lay.addWidget(brand,alignment=Qt.AlignCenter)
        lay.addWidget(self.label('UBAH IDE MENJADI PENCAPAIAN','Tagline'),alignment=Qt.AlignCenter)
        lay.addSpacing(8)
        heading=self.label(title,'PageTitle')
        heading.setAlignment(Qt.AlignCenter)
        heading.setWordWrap(True)
        lay.addWidget(heading)
        sub=self.label(subtitle,'Muted')
        sub.setAlignment(Qt.AlignCenter)
        sub.setWordWrap(True)
        lay.addWidget(sub)
        outer.addWidget(card,alignment=Qt.AlignCenter)
        return page,lay,outer

    def show_signup_page(self):
        page,lay,outer=self.auth_page_shell('Buat Akun Baru','Daftarkan akun untuk mulai berkolaborasi di MORPHIA.')
        fields={}
        form=QFormLayout()
        form.setSpacing(10)
        for key,placeholder in [
            ('NIM','Masukkan NIM'),('Nama lengkap','Masukkan nama lengkap'),
            ('Nama pengguna','Buat username'),('Email','Masukkan email'),
            ('Kata sandi','Minimal 8 karakter'),('Konfirmasi kata sandi','Ulangi kata sandi')
        ]:
            edit=QLineEdit()
            edit.setPlaceholderText(placeholder)
            if key in ('Kata sandi','Konfirmasi kata sandi'):
                edit.setEchoMode(QLineEdit.Password)
            fields[key]=edit
            form.addRow(key,edit)
        role=QComboBox()
        role.addItem('Anggota','Member')
        role.addItem('Ketua Proyek','Project Leader')
        form.addRow('Peran awal',role)
        lay.addLayout(form)
        submit=QPushButton('BUAT AKUN')
        submit.setObjectName('Primary')
        lay.addWidget(submit)
        back=QPushButton('Kembali ke Login')
        back.setFlat(True)
        lay.addWidget(back)
        submit.clicked.connect(lambda:self._submit_signup(fields,role))
        back.clicked.connect(self.show_login)
        self.setCentralWidget(ImageBackdrop(page,'assets/backgrounds/morphia_login_background.png'))

    def _submit_signup(self, fields, role):
        try:
            if fields['Kata sandi'].text()!=fields['Konfirmasi kata sandi'].text():
                raise ValueError('Konfirmasi kata sandi belum cocok.')
            register(fields['Nama lengkap'].text(),fields['NIM'].text(),fields['Nama pengguna'].text(),
                     fields['Email'].text(),fields['Kata sandi'].text(),role.currentData())
            QMessageBox.information(self,'Berhasil','Akun berhasil dibuat. Silakan masuk.')
            self.show_login()
        except Exception as exc:
            QMessageBox.warning(self,'Registrasi',str(exc))

    def show_forgot_password_page(self):
        page,lay,outer=self.auth_page_shell('Lupa Kata Sandi?','Masukkan email atau NIM akunmu untuk mendapatkan bantuan pemulihan akses.')
        form=QFormLayout()
        identity=QLineEdit()
        identity.setPlaceholderText('Email atau NIM')
        form.addRow('Email / NIM',identity)
        lay.addLayout(form)
        note=self.label('Permintaan pemulihan akan ditangani oleh administrator. Reset otomatis melalui email belum diaktifkan.','Muted')
        note.setWordWrap(True)
        lay.addWidget(note)
        submit=QPushButton('KIRIM PERMINTAAN')
        submit.setObjectName('Primary')
        lay.addWidget(submit)
        back=QPushButton('Kembali ke Login')
        back.setFlat(True)
        lay.addWidget(back)
        def send_request():
            value=identity.text().strip()
            if not value:
                QMessageBox.warning(self,'Data belum lengkap','Masukkan email atau NIM terlebih dahulu.')
                return
            try:
                found=query('SELECT id FROM users WHERE email=:v OR nim=:v LIMIT 1',{'v':value})
                if not found:
                    QMessageBox.information(self,'Permintaan pemulihan','Akun tidak ditemukan. Periksa kembali email atau NIM yang dimasukkan.')
                    return
                QMessageBox.information(self,'Permintaan diterima','Akun ditemukan. Silakan hubungi administrator MORPHIA untuk mengatur ulang kata sandi. Fitur pengiriman email reset belum dikonfigurasi.')
            except Exception as exc:
                QMessageBox.warning(self,'Permintaan gagal',str(exc))
        submit.clicked.connect(send_request)
        back.clicked.connect(self.show_login)
        self.setCentralWidget(ImageBackdrop(page,'assets/backgrounds/morphia_login_background.png'))

    def do_login(self):
        try:
            self.user=login(self.login_id.text(),self.login_pw.text()); self.ensure_social_tables(); self.ensure_group_chat_schema(); self.build_app()
        except Exception as e: QMessageBox.warning(self,'Masuk',str(e))

    def build_app(self):
        root=QWidget()
        shell=QHBoxLayout(root)
        shell.setContentsMargins(16,14,16,16)
        shell.setSpacing(12)

        # Sidebar has its own wallpaper, distinct from the main workspace wallpaper.
        nav=QFrame()
        nav.setObjectName('Nav')
        nav.setFixedWidth(236)
        nav.setStyleSheet("QFrame#Nav { background: transparent; border: 1px solid rgba(216,180,254,180); border-radius: 22px; }")
        nav_stack=QStackedLayout(nav)
        nav_stack.setStackingMode(QStackedLayout.StackAll)
        self.sidebar_wall=RoundedWallpaper(radius=22)
        self.sidebar_wall.setStyleSheet("background: transparent; border-radius: 22px;")
        self.sidebar_wall.lower()
        nav_content=QWidget()
        nav_content.setStyleSheet("background: transparent;")
        nav_stack.addWidget(self.sidebar_wall)
        nav_stack.addWidget(nav_content)
        nav_stack.setCurrentWidget(nav_content)
        nav_outer=QVBoxLayout(nav_content)
        nav_outer.setContentsMargins(0,0,0,0)
        nav_outer.setSpacing(0)
        nav_scroll=QScrollArea()
        nav_scroll.setObjectName('SidebarScroll')
        nav_scroll.setWidgetResizable(True)
        nav_scroll.setFrameShape(QFrame.NoFrame)
        nav_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        nav_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        nav_scroll.setStyleSheet("QScrollArea#SidebarScroll { background:transparent; border:0; } QScrollArea#SidebarScroll QWidget { background:transparent; }")
        nav_items=QWidget()
        nav_items.setStyleSheet("background:transparent;")
        nav_scroll.setWidget(nav_items)
        nav_outer.addWidget(nav_scroll)
        nv=QVBoxLayout(nav_items)
        nv.setContentsMargins(12,18,12,14)
        nv.setSpacing(6)

        brandrow=QHBoxLayout()
        logo=QLabel()
        pix=QPixmap(os.path.join('assets','logos','morphia_butterfly.png'))
        if not pix.isNull():
            logo.setPixmap(pix.scaled(40,38,Qt.KeepAspectRatio,Qt.SmoothTransformation))
        brandrow.addWidget(logo)
        brand_name=self.label('MORPHIA','Brand')
        brand_name.setStyleSheet("font-size:23px; letter-spacing:1px; font-weight:800;")
        brandrow.addWidget(brand_name)
        brandrow.addStretch()
        nv.addLayout(brandrow)
        nv.addSpacing(10)

        self.nav_buttons={}
        self.nav_groups={}
        # Keep every existing MORPHIA page; organize them into collapsible sidebar sections.
        nav_sections=[
            ('Dashboard','🏠',[('Dashboard','Dashboard')]),
            ('Workspace','🗓️',[
                ('Projects','Projects'),('Tasks','Tasks'),('Timeline & Calendar','Timeline'),
                ('Analytics','Analytics'),('Reports','Reports')]),
            ('Collaboration','🌱',[
                ('My Groups','My Groups'),('Friends','Friends'),('Team Chat','Team Chat'),
                ('File Sharing','File Sharing'),('Meetings & Notes','Meetings')]),
            ('Management','💻',[
                ('Team Members','Team'),('Member Performance','Performance'),
                ('Task Approval','Task Approval'),('Activity History','Dashboard')]),
            ('Account','💡',[('Notifications','Notifications'),('Profile & Settings','Profil')])
        ]
        if self.user.get('role_name')=='Admin':
            nav_sections.append(('Admin','🛡️',[
                ('User Management','Admin'),('System Management','Admin')]))
        for section,ico,items in nav_sections:
            if section=='Dashboard':
                btn=QPushButton(f'{ico}   Dashboard')
                btn.setMinimumHeight(40); btn.setCursor(Qt.PointingHandCursor)
                btn.setObjectName('NavItem')
                btn.setStyleSheet("QPushButton#NavItem { background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #A855F7,stop:1 #C084FC); color:white; border:1px solid #E9B8FF; border-radius:13px; text-align:left; padding:7px 8px; font-weight:800; }")
                btn.clicked.connect(lambda checked=False:self.open_page('Dashboard'))
                nv.addWidget(btn); self.nav_buttons['Dashboard']=btn
                continue
            head=QPushButton(f'{ico}   {section}                         ⌄')
            head.setCheckable(True); head.setChecked(section in ('Workspace','Collaboration'))
            head.setMinimumHeight(38); head.setCursor(Qt.PointingHandCursor)
            head.setObjectName('NavItem')
            head.setStyleSheet("QPushButton#NavItem { background:transparent; border:none; border-radius:12px; color:palette(text); text-align:left; padding:7px 8px; font-weight:750; } QPushButton#NavItem:hover { color:#F0ABFC; }")
            submenu=QWidget(); sub=QVBoxLayout(submenu); sub.setContentsMargins(12,1,2,5); sub.setSpacing(2)
            for label,target in items:
                item=QPushButton('   •  '+label)
                item.setMinimumHeight(32); item.setCursor(Qt.PointingHandCursor)
                item.setObjectName('NavSubItem')
                item.setStyleSheet("QPushButton#NavSubItem { background:transparent; border:none; border-radius:10px; color:palette(text); text-align:left; padding:5px 8px; font-weight:550; } QPushButton#NavSubItem:hover { background:rgba(168,85,247,35); color:#F0ABFC; }")
                item.clicked.connect(lambda checked=False,n=target:self.open_page(n))
                sub.addWidget(item); self.nav_buttons[label]=item
            submenu.setVisible(head.isChecked())
            head.toggled.connect(submenu.setVisible)
            nv.addWidget(head); nv.addWidget(submenu)
            self.nav_groups[section]=(head,submenu)
            self.nav_buttons[section]=head
        nv.addStretch()

        content=QVBoxLayout()
        content.setSpacing(12)
        top=QFrame()
        top.setObjectName('Panel')
        tl=QHBoxLayout(top)
        tl.setContentsMargins(16,10,16,10)
        search=QPushButton('⌕  Search anything in MORPHIA...     Ctrl + K')
        search.setMinimumWidth(300)
        search.clicked.connect(self.global_search)
        tl.addWidget(search)
        tl.addStretch()

        bell=QPushButton('🔔')
        bell.setToolTip('Notifications')
        bell.setFixedWidth(42)
        bell.clicked.connect(lambda:self.open_page('Notifications'))
        tl.addWidget(bell)

        theme=QPushButton('☼  ◐')
        theme.setToolTip('Switch Dark / Light mode')
        theme.clicked.connect(self.toggle_theme)
        tl.addWidget(theme)

        # Profile identity block: avatar initials, full name and NIM are always visible.
        profile=QFrame()
        profile.setObjectName('ProfileCard')
        profile.setStyleSheet(
            "QFrame#ProfileCard { background: rgba(130,75,190,95); "
            "border:1px solid rgba(225,190,255,190); border-radius:18px; }"
        )
        pl=QHBoxLayout(profile)
        pl.setContentsMargins(9,5,12,5)
        avatar=QLabel(''.join([part[0] for part in self.user.get('full_name','M').split()[:2]]).upper())
        self.header_avatar=avatar
        avatar.setAlignment(Qt.AlignCenter)
        avatar.setFixedSize(42,42)
        avatar.setStyleSheet(
            "background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #E879F9,stop:1 #818CF8);"
            "color:white;border:2px solid #F5D0FE;border-radius:21px;font-size:14px;font-weight:900;"
        )
        photo_path=self.avatar_path()
        if os.path.exists(photo_path):
            photo=QPixmap(photo_path)
            if not photo.isNull():
                avatar.setPixmap(self.circular_avatar_pixmap(photo_path,42))
        pl.addWidget(avatar)
        identity=QVBoxLayout()
        name_label=self.label(self.user.get('full_name','MORPHIA User'),'CardTitle')
        nim_label=self.label('NIM: '+str(self.user.get('nim') or 'Not provided'),'Muted')
        identity.addWidget(name_label)
        identity.addWidget(nim_label)
        pl.addLayout(identity)
        tl.addWidget(profile)

        logout=QPushButton('Logout')
        logout.clicked.connect(self.logout)
        tl.addWidget(logout)
        content.addWidget(top)

        self.stack=RoundedPageStack()
        content.addWidget(self.stack,1)
        shell.addWidget(nav)
        shell.addLayout(content,1)

        # Main content keeps the soft butterfly wallpaper; sidebar uses its own image above.
        self._main_backdrop=ImageBackdrop(root,'assets/backgrounds/dashboard_dark.png' if self.theme=='dark' else 'assets/backgrounds/dashboard_light.png')
        self.setCentralWidget(self._main_backdrop)
        self.update_wallpapers()
        names=['Dashboard','My Groups','Friends','Group Detail','Projects','Tasks','Task Approval','Team','Timeline','Analytics','Reports',
               'Performance','Notifications','Team Chat','File Sharing','Meetings','Profil','Admin']
        for name in names:
            page=self.make_page(name)
            self.pages[name]=page
            self.stack.addWidget(page)
        QShortcut(QKeySequence('Ctrl+K'),self,activated=self.global_search)
        QShortcut(QKeySequence('Ctrl+N'),self,activated=lambda:self.quick_create('Tasks'))
        self.open_page('Dashboard')
        # Refresh the currently selected conversation periodically so messages
        # from other logged-in users appear without reopening the room.
        self.chat_refresh_timer=QTimer(self)
        self.chat_refresh_timer.setInterval(3000)
        self.chat_refresh_timer.timeout.connect(self.refresh_open_chat_messages)
        self.chat_refresh_timer.start()

    def refresh_open_chat_messages(self):
        if self.stack is None or not getattr(self,'current_room',None):
            return
        if self.stack.currentWidget() is not self.pages.get('Team Chat'):
            return
        item=self.chat_rooms.currentItem() if hasattr(self,'chat_rooms') else None
        if item is not None:
            self.load_chat(item)

    def ensure_social_tables(self):
        statements=[
        """CREATE TABLE IF NOT EXISTS friendships (
            id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
            requester_id BIGINT UNSIGNED NOT NULL,
            addressee_id BIGINT UNSIGNED NOT NULL,
            status ENUM('Pending','Accepted','Rejected') NOT NULL DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            UNIQUE KEY uq_friend_pair (requester_id, addressee_id),
            INDEX idx_friend_addressee_status (addressee_id,status),
            CONSTRAINT fk_friend_requester FOREIGN KEY (requester_id) REFERENCES users(id) ON DELETE CASCADE,
            CONSTRAINT fk_friend_addressee FOREIGN KEY (addressee_id) REFERENCES users(id) ON DELETE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""",
        """CREATE TABLE IF NOT EXISTS morphia_groups (
            id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(150) NOT NULL,
            description TEXT NULL,
            created_by BIGINT UNSIGNED NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            CONSTRAINT fk_morphia_group_creator FOREIGN KEY (created_by) REFERENCES users(id)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""",
        """CREATE TABLE IF NOT EXISTS morphia_group_members (
            id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
            group_id BIGINT UNSIGNED NOT NULL,
            user_id BIGINT UNSIGNED NOT NULL,
            role ENUM('Group Leader','Project Manager','Admin','Secretary','Finance','Designer','Developer','Member') NOT NULL DEFAULT 'Member',
            status ENUM('Active','Invited','Left') NOT NULL DEFAULT 'Active',
            joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE KEY uq_group_user (group_id,user_id),
            INDEX idx_group_members_user (user_id,status),
            CONSTRAINT fk_group_member_group FOREIGN KEY (group_id) REFERENCES morphia_groups(id) ON DELETE CASCADE,
            CONSTRAINT fk_group_member_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""",
        """CREATE TABLE IF NOT EXISTS morphia_group_invites (
            id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
            group_id BIGINT UNSIGNED NOT NULL,
            invited_user_id BIGINT UNSIGNED NOT NULL,
            invited_by BIGINT UNSIGNED NOT NULL,
            status ENUM('Pending','Accepted','Rejected') NOT NULL DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE KEY uq_group_invite (group_id,invited_user_id),
            CONSTRAINT fk_group_invite_group FOREIGN KEY (group_id) REFERENCES morphia_groups(id) ON DELETE CASCADE,
            CONSTRAINT fk_group_invite_user FOREIGN KEY (invited_user_id) REFERENCES users(id) ON DELETE CASCADE,
            CONSTRAINT fk_group_invite_by FOREIGN KEY (invited_by) REFERENCES users(id)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4"""
        ]
        for statement in statements:
            query(statement,fetch=False)

    def ensure_group_chat_schema(self):
        """Allow chat rooms to belong to My Groups as well as projects."""
        cols=query("SELECT COLUMN_NAME,IS_NULLABLE FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='chat_rooms'")
        by_name={c['COLUMN_NAME']:c for c in cols}
        if 'project_id' in by_name and by_name['project_id']['IS_NULLABLE']=='NO':
            query('ALTER TABLE chat_rooms MODIFY project_id BIGINT UNSIGNED NULL',fetch=False)
        if 'morphia_group_id' not in by_name:
            query('ALTER TABLE chat_rooms ADD COLUMN morphia_group_id BIGINT UNSIGNED NULL',fetch=False)
        indexes=query("SELECT INDEX_NAME FROM information_schema.STATISTICS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='chat_rooms'")
        if not any(i['INDEX_NAME']=='uq_chat_morphia_group' for i in indexes):
            query('CREATE UNIQUE INDEX uq_chat_morphia_group ON chat_rooms(morphia_group_id)',fetch=False)
        constraints=query("SELECT CONSTRAINT_NAME FROM information_schema.TABLE_CONSTRAINTS WHERE CONSTRAINT_SCHEMA=DATABASE() AND TABLE_NAME='chat_rooms' AND CONSTRAINT_TYPE='FOREIGN KEY'")
        if not any(c['CONSTRAINT_NAME']=='fk_chat_morphia_group' for c in constraints):
            query('ALTER TABLE chat_rooms ADD CONSTRAINT fk_chat_morphia_group FOREIGN KEY (morphia_group_id) REFERENCES morphia_groups(id) ON DELETE CASCADE',fetch=False)
        group_cols=query("SELECT COLUMN_NAME FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='morphia_groups'")
        if not any(c['COLUMN_NAME']=='chat_enabled' for c in group_cols):
            query('ALTER TABLE morphia_groups ADD COLUMN chat_enabled TINYINT(1) NOT NULL DEFAULT 1',fetch=False)

    def ensure_group_chat_room(self,group_id):
        group=query('SELECT id,name,chat_enabled FROM morphia_groups WHERE id=:g',{'g':group_id})
        if not group or not bool(group[0].get('chat_enabled',1)):
            return None
        rows=query('SELECT id FROM chat_rooms WHERE morphia_group_id=:g LIMIT 1',{'g':group_id})
        if rows:
            room_id=int(rows[0]['id'])
        else:
            room_id=insert("INSERT INTO chat_rooms(project_id,morphia_group_id,title,room_type) VALUES(NULL,:g,:t,'Group')",
                           {'g':group_id,'t':group[0]['name']})
        members=query("SELECT user_id FROM morphia_group_members WHERE group_id=:g AND status='Active'",{'g':group_id})
        for member in members:
            query('INSERT IGNORE INTO chat_room_members(room_id,user_id) VALUES(:r,:u)',
                  {'r':room_id,'u':member['user_id']},fetch=False)
        return room_id

    def notify_user(self,user_id,category,title,message):
        insert("INSERT INTO notifications(user_id,category,title,message) VALUES(:u,:c,:t,:m)",
               {'u':user_id,'c':category,'t':title,'m':message})

    def open_friends_page(self):
        self.open_page('Friends')

    def refresh_friends(self):
        while self.friends_layout.count():
            item=self.friends_layout.takeAt(0)
            widget=item.widget()
            if widget: widget.deleteLater()
        search=QLineEdit()
        search.setPlaceholderText('Search by name, username, or NIM...')
        tabs=QTabWidget()
        allw=QWidget(); al=QVBoxLayout(allw)
        reqw=QWidget(); rl=QVBoxLayout(reqw)
        self.friends_list=QListWidget(); al.addWidget(self.friends_list)
        self.friend_requests=QListWidget(); rl.addWidget(self.friend_requests)
        reqrows=query("""SELECT f.id,u.id user_id,u.full_name,u.username,u.nim
                         FROM friendships f JOIN users u ON u.id=f.requester_id
                         WHERE f.addressee_id=:u AND f.status='Pending' ORDER BY f.created_at DESC""",{'u':self.user['id']})
        for row in reqrows:
            item=QListWidgetItem(f"✉  {row['full_name']}  ·  @{row['username']}  ·  NIM {row['nim']}")
            item.setData(Qt.UserRole,row['id']); self.friend_requests.addItem(item)
            actions=QWidget(); h=QHBoxLayout(actions); h.setContentsMargins(4,2,4,2)
            accept=QPushButton('✓ Accept'); accept.setObjectName('Primary')
            reject=QPushButton('✕ Reject')
            accept.clicked.connect(lambda checked=False,fid=row['id']:self.respond_friend_request(fid,'Accepted'))
            reject.clicked.connect(lambda checked=False,fid=row['id']:self.respond_friend_request(fid,'Rejected'))
            h.addWidget(accept); h.addWidget(reject)
            self.friend_requests.setItemWidget(item,actions)
        sentrows=query("""SELECT f.id,u.full_name,u.username,u.nim FROM friendships f
                          JOIN users u ON u.id=f.addressee_id
                          WHERE f.requester_id=:u AND f.status='Pending' ORDER BY f.created_at DESC""",{'u':self.user['id']})
        for row in sentrows:
            item=QListWidgetItem(f"↗  Sent to {row['full_name']}  ·  @{row['username']}  ·  Pending")
            item.setData(Qt.UserRole,row['id']); self.friend_requests.addItem(item)
            cancel=QPushButton('Cancel Request')
            cancel.clicked.connect(lambda checked=False,fid=row['id']:self.cancel_friend_request(fid))
            self.friend_requests.setItemWidget(item,cancel)
        allrows=query("""SELECT u.id,u.full_name,u.username,u.nim
                         FROM friendships f JOIN users u
                         ON u.id=CASE WHEN f.requester_id=:u THEN f.addressee_id ELSE f.requester_id END
                         WHERE (f.requester_id=:u OR f.addressee_id=:u) AND f.status='Accepted'
                         ORDER BY u.full_name""",{'u':self.user['id']})
        for row in allrows:
            item=QListWidgetItem(f"●  {row['full_name']}  ·  @{row['username']}  ·  NIM {row['nim']}")
            item.setData(Qt.UserRole,row['id']); self.friends_list.addItem(item)
        tabs.addTab(allw,f"All Friends ({len(allrows)})")
        tabs.addTab(reqw,f"Requests ({len(reqrows)+len(sentrows)})")
        addrow=QHBoxLayout(); addrow.addWidget(search)
        self.friends_layout.addLayout(addrow)
        self.friends_layout.addWidget(tabs)
        addrow=QHBoxLayout()
        add=QPushButton('+ Add Friend'); add.setObjectName('Primary')
        add.clicked.connect(lambda:self.search_and_add_friend(search.text()))
        addrow.addWidget(add)
        self.friends_layout.addLayout(addrow)
        search.textChanged.connect(lambda text:self.filter_friend_results(text))
        self._friend_search=search

    def filter_friend_results(self,text):
        if not hasattr(self,'friends_list'): return
        needle=text.lower().strip()
        for i in range(self.friends_list.count()):
            item=self.friends_list.item(i)
            item.setHidden(bool(needle) and needle not in item.text().lower())

    def search_and_add_friend(self,term):
        term=(term or '').strip()
        if not term:
            QMessageBox.information(self,'Add Friend','Enter a name, username, or NIM first.')
            return
        rows=query("""SELECT id,full_name,username,nim FROM users
                      WHERE is_active=1 AND id<>:u
                      AND (full_name LIKE :q OR username LIKE :q OR nim LIKE :q)
                      ORDER BY full_name LIMIT 20""",{'u':self.user['id'],'q':f'%{term}%'})
        if not rows:
            QMessageBox.information(self,'Add Friend','No matching users were found.')
            return
        d=QDialog(self); d.setWindowTitle('Add Friend'); d.resize(460,360); lay=QVBoxLayout(d)
        lst=QListWidget(); lay.addWidget(lst)
        for row in rows:
            it=QListWidgetItem(f"{row['full_name']}  ·  @{row['username']}  ·  NIM {row['nim']}")
            it.setData(Qt.UserRole,row['id']); lst.addItem(it)
        send=QPushButton('Send Friend Request'); send.setObjectName('Primary'); lay.addWidget(send)
        def submit():
            it=lst.currentItem()
            if not it:
                QMessageBox.information(d,'Add Friend','Select a user first.'); return
            target=int(it.data(Qt.UserRole)); me=self.user['id']
            existing=query("""SELECT id,status FROM friendships
                              WHERE (requester_id=:a AND addressee_id=:b)
                                 OR (requester_id=:b AND addressee_id=:a) LIMIT 1""",{'a':me,'b':target})
            if existing:
                if existing[0]['status']=='Accepted':
                    QMessageBox.information(d,'Add Friend','You are already friends.')
                elif existing[0]['status']=='Pending':
                    QMessageBox.information(d,'Add Friend','A friend request is already pending.')
                else:
                    query("UPDATE friendships SET requester_id=:a,addressee_id=:b,status='Pending' WHERE id=:id",
                          {'a':me,'b':target,'id':existing[0]['id']},fetch=False)
            else:
                insert("INSERT INTO friendships(requester_id,addressee_id,status) VALUES(:a,:b,'Pending')",{'a':me,'b':target})
            self.notify_user(target,'Friend Request','New friend request',f"{self.user['full_name']} sent you a friend request.")
            QMessageBox.information(d,'Add Friend','Friend request sent.')
            d.accept(); self.refresh_friends()
        send.clicked.connect(submit); d.exec()

    def cancel_friend_request(self,friendship_id):
        query("DELETE FROM friendships WHERE id=:id AND requester_id=:u AND status='Pending'",
              {'id':friendship_id,'u':self.user['id']},fetch=False)
        self.refresh_friends()

    def respond_friend_request(self,friendship_id,status):
        row=query("SELECT requester_id FROM friendships WHERE id=:id AND addressee_id=:u AND status='Pending'",
                  {'id':friendship_id,'u':self.user['id']})
        if not row: return
        query("UPDATE friendships SET status=:s WHERE id=:id",{'s':status,'id':friendship_id},fetch=False)
        if status=='Accepted':
            self.notify_user(row[0]['requester_id'],'Friend Request Accepted','Friend request accepted',
                             f"{self.user['full_name']} accepted your friend request.")
        self.refresh_friends()

    def refresh_groups(self):
        while self.groups_layout.count():
            item=self.groups_layout.takeAt(0); widget=item.widget()
            if widget: widget.deleteLater()
        top=QHBoxLayout()
        intro=self.label('Create a group or open one of your collaborative workspaces.','Muted')
        top.addWidget(intro); top.addStretch()
        create=QPushButton('+ Create Group'); create.setObjectName('Primary')
        create.clicked.connect(self.create_group_dialog); top.addWidget(create)
        self.groups_layout.addLayout(top)
        rows=query("""SELECT g.id,g.name,g.description,u.full_name,
                      (SELECT COUNT(*) FROM morphia_group_members gm WHERE gm.group_id=g.id AND gm.status='Active') member_count,
                      gm.role
                      FROM morphia_group_members gm JOIN morphia_groups g ON g.id=gm.group_id
                      JOIN users u ON u.id=g.created_by
                      WHERE gm.user_id=:u AND gm.status='Active' ORDER BY g.created_at DESC""",{'u':self.user['id']})
        for row in rows:
            # Backfill chat rooms for groups created before this feature was added.
            self.ensure_group_chat_room(row['id'])
            card,lay=self.panel(); card.setMinimumHeight(92)
            h=QHBoxLayout(); emblem=self.label('🦋','PageTitle'); h.addWidget(emblem)
            details=QVBoxLayout()
            details.addWidget(self.label(row['name'],'CardTitle'))
            details.addWidget(self.label(f"{row['member_count']} Members  ·  Leader: {row['full_name']}  ·  Your role: {row['role']}",'Muted'))
            h.addLayout(details,1)
            openbtn=QPushButton('Open Group  ›'); openbtn.clicked.connect(lambda checked=False,gid=row['id']:self.open_group_detail(gid))
            h.addWidget(openbtn); lay.addLayout(h); self.groups_layout.addWidget(card)
        invites=query("""SELECT i.id,g.name,u.full_name FROM morphia_group_invites i
                         JOIN morphia_groups g ON g.id=i.group_id JOIN users u ON u.id=i.invited_by
                         WHERE i.invited_user_id=:u AND i.status='Pending' ORDER BY i.created_at DESC""",{'u':self.user['id']})
        if invites:
            title=self.label('Pending Group Invitations','CardTitle'); self.groups_layout.addWidget(title)
            for inv in invites:
                roww=QHBoxLayout(); roww.addWidget(self.label(f"{inv['name']} · invited by {inv['full_name']}"))
                accept=QPushButton('Accept'); reject=QPushButton('Reject')
                accept.clicked.connect(lambda checked=False,x=inv['id']:self.respond_group_invite(x,'Accepted'))
                reject.clicked.connect(lambda checked=False,x=inv['id']:self.respond_group_invite(x,'Rejected'))
                roww.addWidget(accept); roww.addWidget(reject); self.groups_layout.addLayout(roww)
        self.groups_layout.addStretch()

    def create_group_dialog(self):
        d=QDialog(self); d.setWindowTitle('Create Group'); d.resize(480,360)
        lay=QVBoxLayout(d); form=QFormLayout()
        name=QLineEdit(); name.setPlaceholderText('e.g. Creative Team')
        desc=QTextEdit(); desc.setPlaceholderText('Describe your group...')
        form.addRow('Group Name *',name); form.addRow('Description',desc); lay.addLayout(form)
        note=self.label('You will automatically become the Group Leader.','Muted'); lay.addWidget(note)
        btn=QPushButton('Create Group'); btn.setObjectName('Primary'); lay.addWidget(btn)
        def save():
            title=name.text().strip()
            if not title:
                QMessageBox.warning(d,'Create Group','Group name is required.'); return
            gid=insert('INSERT INTO morphia_groups(name,description,created_by) VALUES(:n,:d,:u)',
                       {'n':title,'d':desc.toPlainText().strip(),'u':self.user['id']})
            insert("INSERT INTO morphia_group_members(group_id,user_id,role,status) VALUES(:g,:u,'Group Leader','Active')",
                   {'g':gid,'u':self.user['id']})
            self.ensure_group_chat_room(gid)
            self.log('Group created',None,title)
            d.accept(); self.open_group_detail(gid)
        btn.clicked.connect(save); d.exec()

    def respond_group_invite(self,invite_id,status):
        row=query("SELECT group_id FROM morphia_group_invites WHERE id=:i AND invited_user_id=:u AND status='Pending'",
                  {'i':invite_id,'u':self.user['id']})
        if not row: return
        query("UPDATE morphia_group_invites SET status=:s WHERE id=:i",{'s':status,'i':invite_id},fetch=False)
        if status=='Accepted':
            query("INSERT INTO morphia_group_members(group_id,user_id,role,status) VALUES(:g,:u,'Member','Active') "
                  "ON DUPLICATE KEY UPDATE status='Active',role='Member'",
                  {'g':row[0]['group_id'],'u':self.user['id']},fetch=False)
            room_id=self.ensure_group_chat_room(row[0]['group_id'])
            if room_id:
                query('INSERT IGNORE INTO chat_room_members(room_id,user_id) VALUES(:r,:u)',
                      {'r':room_id,'u':self.user['id']},fetch=False)
        self.refresh_groups()

    def open_group_detail(self,group_id):
        self.current_group_id=group_id
        self.open_page('Group Detail')

    def refresh_group_detail(self):
        while self.group_detail_layout.count():
            item=self.group_detail_layout.takeAt(0); widget=item.widget()
            if widget: widget.deleteLater()
        group=query("SELECT * FROM morphia_groups WHERE id=:g",{'g':self.current_group_id})
        if not group: return
        group=group[0]; self.ensure_group_chat_room(group['id']); me=query("SELECT role FROM morphia_group_members WHERE group_id=:g AND user_id=:u AND status='Active'",
                                 {'g':group['id'],'u':self.user['id']})
        if not me:
            self.group_detail_layout.addWidget(self.label('You are not an active member of this group.','Muted')); return
        role=me[0]['role']; leader=(role=='Group Leader')
        head=QHBoxLayout()
        head.addWidget(self.label('🦋  '+group['name'],'PageTitle')); head.addStretch()
        head.addWidget(self.label('♛ '+role,'CardTitle')); self.group_detail_layout.addLayout(head)
        if leader:
            controls=QHBoxLayout()
            invite=QPushButton('+ Add Member'); invite.setObjectName('Primary'); invite.clicked.connect(self.invite_group_member)
            delete_group=QPushButton('Delete Group'); delete_group.setObjectName('Danger')
            delete_group.clicked.connect(lambda checked=False,gid=group['id']:self.delete_group(gid))
            controls.addWidget(invite)
            chat_state=query('SELECT chat_enabled FROM morphia_groups WHERE id=:g',{'g':group['id']})
            if chat_state and not bool(chat_state[0].get('chat_enabled',1)):
                recreate=QPushButton('Recreate Group Chat')
                recreate.clicked.connect(lambda checked=False,gid=group['id']:self.recreate_group_chat(gid))
                controls.addWidget(recreate)
            delete_group.setText('Delete Group')
            controls.addWidget(delete_group); controls.addStretch()
            self.group_detail_layout.addLayout(controls)
        members=query("""SELECT gm.id,gm.user_id,u.full_name,u.nim,u.username,gm.role
                         FROM morphia_group_members gm JOIN users u ON u.id=gm.user_id
                         WHERE gm.group_id=:g AND gm.status='Active' ORDER BY (gm.role='Group Leader') DESC,u.full_name""",
                      {'g':group['id']})
        table=QTableWidget(len(members),4); table.setHorizontalHeaderLabels(['Member','NIM','Role','Manage'])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        for i,m in enumerate(members):
            table.setItem(i,0,QTableWidgetItem(m['full_name']+(' (You)' if m['user_id']==self.user['id'] else '')))
            table.setItem(i,1,QTableWidgetItem(str(m['nim'])))
            table.setItem(i,2,QTableWidgetItem(m['role']))
            if leader and m['user_id']!=self.user['id']:
                combo=QComboBox()
                role_options=['Project Manager','Admin','Secretary','Finance','Designer','Developer','Member']
                for r in role_options:
                    combo.addItem(r,r)
                combo.setCurrentIndex(max(0,combo.findData(m['role'])))
                combo.activated.connect(lambda index,cb=combo,mid=m['id']:self.update_group_role(mid,cb.itemData(index)))
                table.setCellWidget(i,3,combo)
            else:
                table.setItem(i,3,QTableWidgetItem('Leader' if m['role']=='Group Leader' else '—'))
        self.group_detail_layout.addWidget(table)
        footer=QHBoxLayout()
        leave=QPushButton('Leave Group')
        leave.clicked.connect(lambda:self.leave_group(group['id']))
        footer.addWidget(leave)
        if leader and len(members)>1:
            transfer=QPushButton('Transfer Leadership')
            transfer.clicked.connect(lambda:self.transfer_group_leadership(group['id']))
            footer.addWidget(transfer)
        self.group_detail_layout.addLayout(footer)

    def invite_group_member(self):
        gid=self.current_group_id
        friends=query("""SELECT u.id,u.full_name,u.username,u.nim FROM friendships f JOIN users u
                       ON u.id=CASE WHEN f.requester_id=:u THEN f.addressee_id ELSE f.requester_id END
                       WHERE (f.requester_id=:u OR f.addressee_id=:u) AND f.status='Accepted'
                       AND NOT EXISTS(SELECT 1 FROM morphia_group_members gm WHERE gm.group_id=:g AND gm.user_id=u.id AND gm.status='Active')
                       ORDER BY u.full_name""",{'u':self.user['id'],'g':gid})
        if not friends:
            QMessageBox.information(self,'Invite Friends','Belum ada teman yang bisa diundang. Tambahkan teman melalui halaman Friends terlebih dahulu.'); return
        d=QDialog(self); d.setWindowTitle('Invite Friends to Group'); d.resize(460,520)
        lay=QVBoxLayout(d)
        lay.addWidget(self.label('Pilih satu atau beberapa teman untuk diundang.','Muted'))
        lst=QListWidget(); lst.setSelectionMode(QAbstractItemView.NoSelection); lay.addWidget(lst,1)
        for f in friends:
            it=QListWidgetItem(f"{f['full_name']} · @{f['username']} · NIM {f['nim']}")
            it.setData(Qt.UserRole,int(f['id'])); it.setFlags(it.flags() | Qt.ItemIsUserCheckable); it.setCheckState(Qt.Unchecked); lst.addItem(it)
        actions=QHBoxLayout(); select_all=QPushButton('Pilih Semua'); send=QPushButton('Kirim Undangan'); send.setObjectName('Primary')
        actions.addWidget(select_all); actions.addStretch(); actions.addWidget(send); lay.addLayout(actions)
        def toggle_all():
            target=Qt.Unchecked if all(lst.item(i).checkState()==Qt.Checked for i in range(lst.count())) else Qt.Checked
            for i in range(lst.count()): lst.item(i).setCheckState(target)
        select_all.clicked.connect(toggle_all)
        def send_invites():
            selected=[lst.item(i) for i in range(lst.count()) if lst.item(i).checkState()==Qt.Checked]
            if not selected:
                QMessageBox.information(d,'Invite Friends','Pilih minimal satu teman terlebih dahulu.'); return
            group=query('SELECT name FROM morphia_groups WHERE id=:g',{'g':gid})
            group_name=group[0]['name'] if group else 'grup'
            sent=0
            for it in selected:
                uid=int(it.data(Qt.UserRole))
                query("""INSERT INTO morphia_group_invites(group_id,invited_user_id,invited_by,status)
                         VALUES(:g,:u,:by,'Pending')
                         ON DUPLICATE KEY UPDATE invited_by=VALUES(invited_by),status='Pending'""",
                      {'g':gid,'u':uid,'by':self.user['id']},fetch=False)
                self.notify_user(uid,'Group Invitation','Undangan grup',f"Kamu diundang ke grup {group_name}.")
                sent+=1
            d.accept()
            QMessageBox.information(self,'Invite Friends',f'{sent} undangan berhasil dikirim. Teman akan masuk ke Group Chat setelah menerima undangan.')
        send.clicked.connect(send_invites); d.exec()

    def update_group_role(self,member_id,new_role):
        allowed={'Project Manager','Admin','Secretary','Finance','Designer','Developer','Member'}
        if new_role not in allowed:
            QMessageBox.warning(self,'Role','Role yang dipilih tidak valid.')
            self.refresh_group_detail()
            return
        try:
            leader=query("SELECT id FROM morphia_group_members WHERE group_id=:g AND user_id=:u AND role='Group Leader' AND status='Active'",
                         {'g':self.current_group_id,'u':self.user['id']})
            if not leader:
                QMessageBox.warning(self,'Akses','Hanya Group Leader yang dapat mengubah role anggota.')
                self.refresh_group_detail()
                return
            target=query("SELECT id FROM morphia_group_members WHERE id=:m AND group_id=:g AND status='Active' AND role<>'Group Leader'",
                         {'m':member_id,'g':self.current_group_id})
            if not target:
                QMessageBox.warning(self,'Role','Anggota tidak ditemukan atau role tidak dapat diubah.')
                self.refresh_group_detail()
                return
            changed=query("UPDATE morphia_group_members SET role=:r WHERE id=:m AND group_id=:g AND status='Active' AND role<>'Group Leader'",
                          {'r':new_role,'m':member_id,'g':self.current_group_id},fetch=False)
            if changed:
                self.log('Group member role updated',None,f'Group {self.current_group_id}: member {member_id} -> {new_role}')
            self.refresh_group_detail()
        except Exception as e:
            QMessageBox.warning(self,'Role','Role gagal diperbarui.\\n\\n'+str(e))
            self.refresh_group_detail()

    def delete_group(self,group_id):
        try:
            row=query("SELECT g.name FROM morphia_groups g JOIN morphia_group_members gm ON gm.group_id=g.id WHERE g.id=:g AND gm.user_id=:u AND gm.role='Group Leader' AND gm.status='Active'",
                      {'g':group_id,'u':self.user['id']})
            if not row:
                QMessageBox.warning(self,'Delete Group','Hanya Group Leader aktif yang dapat menghapus kelompok.')
                return
            answer=QMessageBox.question(
                self,'Konfirmasi Hapus Group',
                f"Yakin ingin menghapus kelompok '{row[0]['name']}'?\\n\\nData anggota dan undangan kelompok ini akan ikut dihapus. Tindakan ini tidak dapat dibatalkan.",
                QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No)
            if answer != QMessageBox.StandardButton.Yes:
                return
            query('DELETE FROM morphia_groups WHERE id=:g',{'g':group_id},fetch=False)
            self.current_group_id=None
            QMessageBox.information(self,'Delete Group','Kelompok berhasil dihapus.')
            self.open_page('My Groups')
        except Exception as e:
            QMessageBox.warning(self,'Delete Group','Kelompok gagal dihapus.\\n\\n'+str(e))

    def leave_group(self,group_id):
        role=query("SELECT role FROM morphia_group_members WHERE group_id=:g AND user_id=:u AND status='Active'",
                   {'g':group_id,'u':self.user['id']})
        if not role: return
        if role[0]['role']=='Group Leader':
            QMessageBox.information(self,'Leave Group','Transfer leadership to another member before leaving this group.')
            return
        query("UPDATE morphia_group_members SET status='Left' WHERE group_id=:g AND user_id=:u",
              {'g':group_id,'u':self.user['id']},fetch=False)
        self.open_page('My Groups')

    def transfer_group_leadership(self,group_id):
        rows=query("""SELECT gm.user_id,u.full_name FROM morphia_group_members gm JOIN users u ON u.id=gm.user_id
                      WHERE gm.group_id=:g AND gm.status='Active' AND gm.user_id<>:u""",
                   {'g':group_id,'u':self.user['id']})
        if not rows: return
        d=QDialog(self); d.setWindowTitle('Transfer Leadership'); lay=QVBoxLayout(d); combo=QComboBox()
        for r in rows: combo.addItem(r['full_name'],r['user_id'])
        lay.addWidget(self.label('Choose the new Group Leader:')); lay.addWidget(combo)
        btn=QPushButton('Transfer'); btn.setObjectName('Primary'); lay.addWidget(btn)
        def transfer():
            target=combo.currentData()
            query("UPDATE morphia_group_members SET role='Member' WHERE group_id=:g AND user_id=:u",
                  {'g':group_id,'u':self.user['id']},fetch=False)
            query("UPDATE morphia_group_members SET role='Group Leader' WHERE group_id=:g AND user_id=:u",
                  {'g':group_id,'u':target},fetch=False)
            d.accept(); self.refresh_group_detail()
        btn.clicked.connect(transfer); d.exec()
    
    def open_page(self,name):
        if name=='Admin' and self.user['role_name']!='Admin': QMessageBox.information(self,'Akses','Halaman ini hanya untuk Admin.'); return
        self.stack.setCurrentWidget(self.pages[name]); self.refresh_page(name)
    def make_page(self,name):
        page=QWidget(); outer=QVBoxLayout(page); outer.setContentsMargins(0,0,0,0); scroll=QScrollArea(); scroll.setWidgetResizable(True); scroll.setFrameShape(QFrame.NoFrame); scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded); scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded); scroll.setAlignment(Qt.AlignTop); content=QWidget(); root=QVBoxLayout(content); root.setContentsMargins(10,8,10,8); root.setSpacing(14)
        if name=='Team Chat':
            root.setSizeConstraint(QLayout.SetDefaultConstraint)
            outer.addWidget(content,1)
        else:
            root.setSizeConstraint(QLayout.SetMinimumSize); scroll.setWidget(content); outer.addWidget(scroll)
        header=QHBoxLayout()
        page_icons={
            'Dashboard':'⌂','Projects':'▱','Tasks':'☑','Task Approval':'✓',
            'Team':'♧','My Groups':'♧','Friends':'♙','Group Detail':'♛','Timeline':'▦','Analytics':'▥','Reports':'▤',
            'Performance':'♙','Notifications':'♢','Team Chat':'▢',
            'File Sharing':'▧','Meetings':'▣','Profil':'◉','Admin':'✥'
        }
        icon_label=self.label(page_icons.get(name,'✦'),'PageTitle')
        icon_label.setStyleSheet('font-size:25px; color:#E9B8FF; padding-right:5px;')
        header.addWidget(icon_label)
        header.addWidget(self.label(self.page_title(name),'PageTitle'))
        header.addStretch()
        if name in ['Projects','Tasks','Task Approval','Team','Timeline','File Sharing','Meetings','Notifications','Reports']:
            add=QPushButton('+ '+({'Projects': 'New Project','Tasks': 'New Task','Task Approval':'Daftar Tinjauan','Team': 'Add Member','Timeline': 'Add Milestone','Team Chat': 'Create Room','File Sharing': 'Upload File','Meetings': 'Schedule Meeting','Notifications': 'Create Reminder','Reports': 'Create Report'}[name])); add.setObjectName('Primary'); add.clicked.connect(self.create_chat_room if name=='Team Chat' else lambda:self.add_record(name)); header.addWidget(add)
        root.addLayout(header)
        if name=='Friends':
            self.friends_layout=QVBoxLayout()
            root.addLayout(self.friends_layout)
        elif name=='My Groups':
            self.groups_layout=QVBoxLayout()
            root.addLayout(self.groups_layout)
        elif name=='Group Detail':
            back=QPushButton('← Back to My Groups'); back.clicked.connect(lambda:self.open_page('My Groups'))
            root.addWidget(back)
            self.group_detail_layout=QVBoxLayout()
            root.addLayout(self.group_detail_layout)
        if name in ['Friends','My Groups','Group Detail']:
            pass
        elif name=='Dashboard':
            welcome=QHBoxLayout()
            title=self.label(f"Welcome Back, {self.user['full_name']}!  👋",'PageTitle')
            welcome.addWidget(title); welcome.addStretch()
            root.addLayout(welcome)
            root.addWidget(self.label("Let's keep your team and projects on track today.",'Muted'))
            grid=QGridLayout(); grid.setSpacing(12); self.metrics={}
            metric_defs=[('projects','Active Projects','#A855F7'),('active','Total Tasks','#67E8F9'),('groups','My Groups','#E879F9'),('pending','Open Tasks','#818CF8')]
            for i,(key,title,color) in enumerate(metric_defs):
                f,l=self.panel(); f.setObjectName('Stat')
                l.addWidget(self.label(title,'CardTitle'))
                val=self.label('0','Metric'); l.addWidget(val)
                hint=self.label('Live workspace overview','Muted'); l.addWidget(hint)
                self.metrics[key]=val; grid.addWidget(f,0,i)
            root.addLayout(grid)
            split=QHBoxLayout(); split.setSpacing(12)
            a,al=self.panel(); al.addWidget(self.label('Project Progress','CardTitle'))
            self.dash_projects=QTableWidget(0,3); self.dash_projects.setHorizontalHeaderLabels(['Project','Progress','Due Date'])
            self.dash_projects.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch); self.dash_projects.setMinimumHeight(190); al.addWidget(self.dash_projects)
            split.addWidget(a,3)
            b,bl=self.panel(); bl.addWidget(self.label('Task Overview','CardTitle'))
            self.dash_deadlines=QTableWidget(0,2); self.dash_deadlines.setHorizontalHeaderLabels(['Upcoming Task','Due Date'])
            self.dash_deadlines.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch); self.dash_deadlines.setMinimumHeight(190); bl.addWidget(self.dash_deadlines)
            split.addWidget(b,2); root.addLayout(split)
            bottom=QHBoxLayout(); bottom.setSpacing(12)
            c,cl=self.panel(); cl.addWidget(self.label('Recent Tasks','CardTitle'))
            self.dash_recent=QTableWidget(0,3); self.dash_recent.setHorizontalHeaderLabels(['Task','Status','Priority'])
            self.dash_recent.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch); self.dash_recent.setMinimumHeight(170); cl.addWidget(self.dash_recent)
            bottom.addWidget(c,3)
            d,dl=self.panel()
            activity_head=QHBoxLayout()
            activity_head.addWidget(self.label('Team Activity','CardTitle'))
            activity_head.addStretch()
            self.clear_activity_btn=QPushButton('Bersihkan Activity')
            self.clear_activity_btn.setObjectName('Secondary')
            self.clear_activity_btn.clicked.connect(self.clear_my_activity)
            activity_head.addWidget(self.clear_activity_btn)
            dl.addLayout(activity_head)
            self.activity=QListWidget(); self.activity.setMinimumHeight(170); dl.addWidget(self.activity)
            bottom.addWidget(d,2); root.addLayout(bottom)
        elif name=='Analytics' or name=='Performance':
            grid=QGridLayout(); self.analytics_labels=[]
            for i,title in enumerate(['Total tugas','Tugas selesai','Tugas terlambat','Rata-rata progres']):
                f,l=self.panel(); l.addWidget(self.label(title,'Muted')); v=self.label('—','Ukuran'); l.addWidget(v); grid.addWidget(f,0,i); self.analytics_labels.append(v)
            root.addLayout(grid)
            charts=QHBoxLayout()
            status_panel,status_layout=self.panel(); status_layout.addWidget(self.label('Distribusi Status Tugas','CardTitle'))
            self.analytics_status_layout=QVBoxLayout(); status_layout.addLayout(self.analytics_status_layout); charts.addWidget(status_panel,1)
            project_panel,project_layout=self.panel(); project_layout.addWidget(self.label('Progres Setiap Proyek','CardTitle'))
            self.analytics_project_layout=QVBoxLayout(); project_layout.addLayout(self.analytics_project_layout); charts.addWidget(project_panel,2)
            root.addLayout(charts)
            self.analytics_table=QTableWidget(); self.analytics_table.setMinimumHeight(190); root.addWidget(self.analytics_table,1)
        elif name=='Team Chat':
            row=QHBoxLayout()
            row.setSpacing(14)
            row.setContentsMargins(0,0,0,0)

            rooms_panel,rooms_layout=self.panel()
            rooms_panel.setObjectName('ChatRoomsPanel')
            rooms_panel.setMinimumWidth(245)
            rooms_panel.setMaximumWidth(310)
            rooms_panel.setSizePolicy(QSizePolicy.Preferred,QSizePolicy.Expanding)
            rooms_head=QHBoxLayout()
            rooms_head.addWidget(self.label('Message Rooms','CardTitle'))
            rooms_head.addStretch()
            create_room=QPushButton('+ Create Room')
            create_room.setObjectName('Primary')
            create_room.clicked.connect(self.create_chat_room)
            rooms_head.addWidget(create_room)
            rooms_layout.addLayout(rooms_head)
            rooms_hint=self.label('Your group conversations','Muted')
            rooms_layout.addWidget(rooms_hint)
            self.chat_rooms=QListWidget()
            self.chat_rooms.setObjectName('ChatRoomList')
            self.chat_rooms.setSpacing(7)
            self.chat_rooms.setMinimumHeight(360)
            self.chat_rooms.setSizePolicy(QSizePolicy.Expanding,QSizePolicy.Expanding)
            self.chat_rooms.setContextMenuPolicy(Qt.CustomContextMenu)
            self.chat_rooms.customContextMenuRequested.connect(self.chat_room_context_menu)
            self.chat_rooms.currentItemChanged.connect(self.load_chat)
            rooms_layout.addWidget(self.chat_rooms,1)
            row.addWidget(rooms_panel,0)

            chatpanel,cp=self.panel()
            chatpanel.setObjectName('ChatConversationPanel')
            chatpanel.setSizePolicy(QSizePolicy.Expanding,QSizePolicy.Expanding)
            chatpanel.setMinimumWidth(420)
            chat_head=QHBoxLayout()
            self.chat_room_title=self.label('Select a message room','CardTitle')
            chat_head.addWidget(self.chat_room_title)
            chat_head.addStretch()
            self.chat_status=self.label('GROUP CHAT','Muted')
            chat_head.addWidget(self.chat_status)
            self.chat_invite_button=QPushButton('+ Invite Friends')
            self.chat_invite_button.setObjectName('Secondary')
            self.chat_invite_button.clicked.connect(self.invite_friends_from_chat)
            self.chat_invite_button.setVisible(False)
            chat_head.addWidget(self.chat_invite_button)
            self.chat_members_button=QPushButton('Members')
            self.chat_members_button.setObjectName('Secondary')
            self.chat_members_button.clicked.connect(self.show_chat_members)
            self.chat_members_button.setVisible(False)
            chat_head.addWidget(self.chat_members_button)
            self.chat_delete_button=QPushButton('Delete Chat')
            self.chat_delete_button.setObjectName('Danger')
            self.chat_delete_button.clicked.connect(self.delete_current_group_chat)
            self.chat_delete_button.setVisible(False)
            chat_head.addWidget(self.chat_delete_button)
            cp.addLayout(chat_head)
            self.chat_messages=QListWidget()
            self.chat_messages.setObjectName('ChatMessages')
            self.chat_messages.setSpacing(10)
            self.chat_messages.setWordWrap(True)
            self.chat_messages.setMinimumHeight(360)
            self.chat_messages.setSizePolicy(QSizePolicy.Expanding,QSizePolicy.Expanding)
            cp.addWidget(self.chat_messages,1)
            self.chat_input=QTextEdit()
            self.chat_input.setObjectName('ChatComposer')
            self.chat_input.setMinimumHeight(58)
            self.chat_input.setMaximumHeight(84)
            self.chat_input.setPlaceholderText('Type your message here...')
            cp.addWidget(self.chat_input)
            sendrow=QHBoxLayout()
            sendrow.addStretch()
            send=QPushButton('Send Message  ➤')
            send.setObjectName('Primary')
            send.setMinimumWidth(150)
            send.clicked.connect(self.send_chat)
            sendrow.addWidget(send)
            cp.addLayout(sendrow)
            row.addWidget(chatpanel,1)
            root.addLayout(row,1)
            page.setMinimumHeight(540)
        elif name=='Profil':
            f,l=self.panel(); self.profile_fields={}
            avatar_row=QHBoxLayout(); self.avatar_preview=QLabel(); self.avatar_preview.setFixedSize(132,132); self.avatar_preview.setAlignment(Qt.AlignCenter)
            self.avatar_preview.setStyleSheet('border:2px solid #A77BFF;border-radius:66px;background:#21183F;color:#DCCBFF;font-size:30px;font-weight:700;')
            self.load_avatar_preview(); avatar_row.addWidget(self.avatar_preview)
            tools=QVBoxLayout(); tools.addWidget(self.label('Foto Profil','CardTitle'))
            pick=QPushButton( 'Choose Profile Photo'); pick.clicked.connect(self.choose_avatar); tools.addWidget(pick)
            remove=QPushButton( 'Remove Photo'); remove.clicked.connect(self.remove_avatar); tools.addWidget(remove)
            tools.addWidget(self.label('Sesuaikan zoom dan bingkai foto sebelum menyimpan.','Muted')); tools.addStretch(); avatar_row.addLayout(tools); l.addLayout(avatar_row)
            for key,value in [('full_name',self.user['full_name']),('username',self.user['username']),('email',self.user['email']),('nim',self.user['nim'])]:
                x=QLineEdit(str(value)); self.profile_fields[key]=x
                title={'full_name':'Nama Lengkap','username':'Nama Pengguna','email':'Email','nim':'NIM'}[key]
                l.addWidget(self.label(title,'Muted')); l.addWidget(x)
            bio=QTextEdit(); self.profile_fields['bio']=bio; l.addWidget(self.label('Tentang Saya','Muted')); l.addWidget(bio)
            save=QPushButton( 'Save Profile'); save.setObjectName('Primary'); save.clicked.connect(self.save_profile); l.addWidget(save)
            password_btn=QPushButton( 'Change Password'); password_btn.clicked.connect(self.change_password); l.addWidget(password_btn)
            root.addWidget(f); root.addStretch()
        elif name=='Admin':
            tabs=QTabWidget(); root.addWidget(tabs,1)
            for tab in ['User Management','System Overview','Audit Logs']:
                w=QWidget(); lay=QVBoxLayout(w); table=QTableWidget(); lay.addWidget(table); tabs.addTab(w,{'User Management':'Pengelolaan Pengguna','System Overview':'Ringkasan Sistem','Audit Logs':'Catatan Audit'}[tab]); setattr(self,'admin_'+tab.split()[0].lower(),table)
            action=QPushButton('Ubah peran pengguna terpilih'); action.clicked.connect(self.change_user_role); root.addWidget(action)
        else:
            toolbar=QHBoxLayout(); self.filters={}; search=QLineEdit(); search.setPlaceholderText('Cari di '+name+'...'); search.textChanged.connect(lambda t,n=name:self.filter_table(n,t)); toolbar.addWidget(search)
            if name in ['Tasks','Projects','Notifications','File Sharing','Meetings','Timeline','Reports']:
                self.filters[name]=search
            root.addLayout(toolbar)
            table=SelectableTable(); table.setAlternatingRowColors(False)
            table.setSelectionBehavior(QAbstractItemView.SelectRows)
            table.setSelectionMode(QAbstractItemView.SingleSelection)
            table.setEditTriggers(QAbstractItemView.NoEditTriggers)
            table.setFocusPolicy(Qt.StrongFocus)
            table.setFocus(Qt.OtherFocusReason)
            table.setSortingEnabled(False)
            table.setStyleSheet('QTableWidget::item:selected { background:#7652B8; color:white; } QTableWidget::item:focus { border:1px solid #B99BFF; }')
            table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
            table.horizontalHeader().setStretchLastSection(True)
            table.verticalHeader().setDefaultSectionSize(34)
            table.setMouseTracking(False)
            table.setShowGrid(False)
            table.setSelectionBehavior(QAbstractItemView.SelectRows)
            table.setSelectionMode(QAbstractItemView.SingleSelection)
            table.setFocusPolicy(Qt.StrongFocus)
            table.cellClicked.connect(lambda row,col,n=name:self.select_table_row(n,row))
            table.cellPressed.connect(lambda row,col,n=name:self.select_table_row(n,row))
            # Nomor urut di vertical header juga harus memilih baris yang sama.
            table.verticalHeader().setSectionsClickable(True)
            table.verticalHeader().sectionClicked.connect(lambda row,n=name:self.select_table_row(n,row))
            table.setStyleSheet(table.styleSheet() + ' QTableWidget::item:selected { background-color:#8B5CF6; color:#FFFFFF; }')
            table.itemSelectionChanged.connect(lambda n=name:self.remember_current_selection(n))
            root.addWidget(table,1); setattr(self,'table_'+self.key(name),table)
            actions=QHBoxLayout()
            for text,action in [('Refresh','refresh'),('Edit','edit'),('Delete','delete')]:
                b=QPushButton(text); b.setMinimumHeight(42); b.setCursor(Qt.PointingHandCursor)
                b.clicked.connect(lambda checked=False,n=name,a=action:self.run_table_action(n,a))
                actions.addWidget(b)
            if name in ['Tasks','Task Approval']:
                for text,fn in ([('Ajukan untuk Ditinjau',self.submit_approval),('Tambah Komentar',self.add_comment)] if name=='Tasks' else [('Setujui',lambda:self.review_approval('Approved')),('Minta Revisi',lambda:self.review_approval('Revision Requested'))]):
                    b=QPushButton(text); b.setMinimumHeight(42); b.setCursor(Qt.PointingHandCursor); b.clicked.connect(fn); actions.addWidget(b)
            if name=='Notifications':
                b=QPushButton('Tandai semua telah dibaca'); b.clicked.connect(self.mark_all_read); actions.addWidget(b)
            if name=='File Sharing':
                b=QPushButton('Unduh yang dipilih'); b.clicked.connect(self.download_file); actions.addWidget(b)
            if name=='Reports':
                b=QPushButton('Ekspor PDF'); b.clicked.connect(lambda:self.export_report('pdf')); actions.addWidget(b); b=QPushButton('Ekspor Excel'); b.clicked.connect(lambda:self.export_report('xlsx')); actions.addWidget(b)
            root.addLayout(actions)
        return page

    def run_table_action(self,name,action):
        """Centralized action dispatcher so toolbar clicks always give feedback."""
        if action=='refresh':
            self.refresh_page(name)
            return
        selected=self.selected_id(name)
        if selected is None:
            self.require_selection(name,'mengubah data' if action=='edit' else 'menghapus data')
            return
        if action=='edit':
            self.edit_selected(name)
        elif action=='delete':
            self.delete_selected(name)

    def page_title(self, name):
        return {'Dashboard':'Dashboard','Projects':'Projects','Tasks':'Tasks','Task Approval':'Task Approval','Team':'Team Members','My Groups':'My Groups','Friends':'Friends','Group Detail':'Group Details','Timeline':'Timeline','Analytics':'Analytics','Reports':'Reports','Performance':'Member Performance','Notifications':'Notifications','Team Chat':'Group Messages','File Sharing':'File Sharing','Meetings':'Meetings','Profil':'Profile & Account Settings','Admin':'Admin Control Center'}.get(name,name)

    def key(self,name): return name.lower().replace(' ','_')
    def table(self,name): return getattr(self,'table_'+self.key(name))
    def scope(self,base,alias='p'):
        if self.user['role_name']=='Admin': return base,{}
        return base+f" AND ({alias}.leader_id=:uid OR EXISTS(SELECT 1 FROM project_members pm WHERE pm.project_id={alias}.id AND pm.user_id=:uid))",{'uid':self.user['id']}

    def refresh_page(self,name):
        try:
            if name=='Dashboard': self.refresh_dashboard(); return
            if name=='Friends': self.refresh_friends(); return
            if name=='My Groups': self.refresh_groups(); return
            if name=='Group Detail': self.refresh_group_detail(); return
            if name=='Team Chat': self.refresh_chat_rooms(); return
            if name=='Profil': return
            if name=='Admin': self.refresh_admin(); return
            if name in ['Analytics','Performance']: self.refresh_analytics(); return
            rows,headers=self.get_rows(name); t=self.table(name)
            t.setUpdatesEnabled(False)
            try:
                t.setSortingEnabled(False); t.clearSelection(); self._selected_ids.pop(name,None)
                t.clearContents(); t.setColumnCount(len(headers)); t.setHorizontalHeaderLabels(headers); t.setRowCount(len(rows))
                for r,row in enumerate(rows):
                    values=list(row.values()) if isinstance(row,dict) else list(row)
                    for c in range(len(headers)):
                        val=values[c] if c<len(values) else ''
                        item=QTableWidgetItem('' if val is None else str(val))
                        item.setFlags((item.flags() | Qt.ItemIsSelectable | Qt.ItemIsEnabled) & ~Qt.ItemIsEditable)
                        if c==0:
                            try: item.setData(Qt.ItemDataRole.UserRole,int(val))
                            except (TypeError,ValueError): item.setData(Qt.ItemDataRole.UserRole,val)
                        t.setItem(r,c,item)
                t.setCurrentCell(-1,-1); t.clearSelection(); t.resizeColumnsToContents()
            finally: t.setUpdatesEnabled(True)
        except Exception as e:
            QMessageBox.warning(self,'Muat ulang gagal',f'Halaman {self.page_title(name)} gagal dimuat ulang.\n\n{e}')
    def get_rows(self,name):
        uid=self.user['id']; role=self.user['role_name']
        if name=='Projects':
            sql="SELECT p.id,p.name,p.category,u.full_name,p.priority,p.status,p.deadline FROM projects p JOIN users u ON u.id=p.leader_id WHERE 1=1"; params={}
            if role!='Admin': sql+=' AND (p.leader_id=:u OR EXISTS(SELECT 1 FROM project_members pm WHERE pm.project_id=p.id AND pm.user_id=:u))'; params={'u':uid}
            return query(sql+' ORDER BY p.created_at DESC',params),['ID','Proyek','Kategori','Ketua','Prioritas','Status','Tenggat']
        if name=='Task Approval':
            rows=query("SELECT a.id,a.task_id,t.title,u.full_name,a.status,a.evidence,a.submitted_at FROM task_approvals a JOIN tasks t ON t.id=a.task_id JOIN users u ON u.id=a.submitted_by WHERE a.status='Pending' ORDER BY a.submitted_at")
            return rows,['ID','ID Tugas','Tugas','Diajukan oleh','Status','Bukti','Tanggal Pengajuan']
        if name=='Tasks':
            sql="SELECT t.id,t.title,p.name,u.full_name,t.priority,t.status,t.deadline FROM tasks t JOIN projects p ON p.id=t.project_id LEFT JOIN users u ON u.id=t.assignee_id WHERE 1=1"; params={}
            if role!='Admin': sql+=' AND (p.leader_id=:u OR t.assignee_id=:u OR EXISTS(SELECT 1 FROM project_members pm WHERE pm.project_id=p.id AND pm.user_id=:u))'; params={'u':uid}
            return query(sql+' ORDER BY t.deadline',params),['ID','Tugas','Proyek','Penanggung Jawab','Prioritas','Status','Tenggat']
        if name=='Team':
            sql="SELECT DISTINCT u.id,u.full_name,u.nim,u.username,u.email,r.name,p.name FROM users u JOIN roles r ON r.id=u.role_id LEFT JOIN project_members pm ON pm.user_id=u.id LEFT JOIN projects p ON p.id=pm.project_id WHERE u.is_active=1"; params={}
            if role!='Admin': sql+=' AND EXISTS(SELECT 1 FROM project_members mine JOIN project_members theirs ON mine.project_id=theirs.project_id WHERE mine.user_id=:u AND theirs.user_id=u.id)'; params={'u':uid}
            return query(sql+' ORDER BY u.full_name',params),['ID','Nama','NIM','Nama Pengguna','Email','Peran','Proyek']
        if name=='Timeline':
            rows=query("SELECT id,project_id,title,description,due_date,status FROM milestones ORDER BY due_date"); return rows,['ID','ID Proyek','Tonggak','Deskripsi','Tenggat','Status']
        if name=='Notifications':
            rows=query('SELECT id,category,title,message,is_read,created_at FROM notifications WHERE user_id=:u ORDER BY created_at DESC',{'u':uid}); return rows,['ID','Kategori','Judul','Pesan','Dibaca','Dibuat']
        if name=='File Sharing':
            rows=query('SELECT id,project_id,name,mime_type,size_bytes,visibility,created_at FROM files WHERE uploader_id=:u OR visibility=\'Project\' ORDER BY created_at DESC',{'u':uid}); return rows,['ID','Proyek','Berkas','Jenis','Ukuran (byte)','Akses','Tanggal Unggah']
        if name=='Meetings':
            sql='SELECT m.id,p.name,m.title,m.agenda,m.meeting_date,m.start_time,m.end_time,m.location,m.meeting_link FROM meetings m LEFT JOIN projects p ON p.id=m.project_id'; return query(sql+' ORDER BY m.meeting_date DESC'),['ID','Proyek','Rapat','Agenda','Tanggal','Mulai','Selesai','Lokasi','Tautan']
        if name=='Reports':
            rows=query('SELECT id,report_name,report_type,file_path,created_at FROM report_history WHERE user_id=:u ORDER BY created_at DESC',{'u':uid}); return rows,['ID','Laporan','Jenis','Lokasi berkas','Dibuat']
        if name=='Team Chat': return [],[]
        return [],[]

    def refresh_dashboard(self):
        uid=self.user['id']; role=self.user['role_name']; p=query("SELECT COUNT(*) n FROM projects" if role=='Admin' else "SELECT COUNT(DISTINCT p.id) n FROM projects p LEFT JOIN project_members pm ON pm.project_id=p.id WHERE p.leader_id=:u OR pm.user_id=:u",{} if role=='Admin' else {'u':uid})[0]['n']
        active=query("SELECT COUNT(*) n FROM projects WHERE status='Active'")[0]['n']
        done=query("SELECT COUNT(*) n FROM tasks WHERE status='Completed'" if role=='Admin' else "SELECT COUNT(*) n FROM tasks WHERE assignee_id=:u AND status='Completed'",{} if role=='Admin' else {'u':uid})[0]['n']
        pending=query("SELECT COUNT(*) n FROM tasks WHERE status NOT IN ('Completed','Cancelled')" if role=='Admin' else "SELECT COUNT(*) n FROM tasks WHERE assignee_id=:u AND status NOT IN ('Completed','Cancelled')",{} if role=='Admin' else {'u':uid})[0]['n']
        groups_count=query("SELECT COUNT(*) n FROM morphia_group_members WHERE user_id=:u AND status='Active'",{'u':uid})[0]['n']
        for k,v in [('projects',p),('active',active),('groups',groups_count),('pending',pending)]: self.metrics[k].setText(str(v))
        prows=query('SELECT p.name,p.deadline,COUNT(t.id) total,SUM(t.status=\'Completed\') done FROM projects p LEFT JOIN tasks t ON t.project_id=p.id GROUP BY p.id ORDER BY p.created_at DESC LIMIT 8')
        self.dash_projects.setRowCount(len(prows))
        for i,r in enumerate(prows):
            vals=[r['name'],f"{int((r['done'] or 0)*100/(r['total'] or 1))}%",r['deadline']]
            for j,v in enumerate(vals): self.dash_projects.setItem(i,j,QTableWidgetItem(str(v or '—')))
        due=query("SELECT title,deadline FROM tasks WHERE deadline>=CURDATE() AND status!='Completed' ORDER BY deadline LIMIT 7")
        self.dash_deadlines.setRowCount(len(due))
        for i,r in enumerate(due):
            self.dash_deadlines.setItem(i,0,QTableWidgetItem(r['title'])); self.dash_deadlines.setItem(i,1,QTableWidgetItem(str(r['deadline'])))
        if hasattr(self,'dash_recent'):
            recent=query("SELECT title,status,priority FROM tasks ORDER BY created_at DESC LIMIT 6")
            self.dash_recent.setRowCount(len(recent))
            for i,r in enumerate(recent):
                for j,k in enumerate(['title','status','priority']):
                    self.dash_recent.setItem(i,j,QTableWidgetItem(str(r[k] or '—')))
        acts=query('SELECT a.action,a.details,a.created_at,u.full_name FROM activity_logs a LEFT JOIN users u ON u.id=a.actor_id WHERE a.actor_id=:u ORDER BY a.created_at DESC LIMIT 8',{'u':self.user['id']})
        self.activity.clear()
        for a in acts: self.activity.addItem(f"{a['full_name'] or 'Sistem'} • {a['action']} • {a['details'] or ''} • {a['created_at']}")

    def clear_my_activity(self):
        answer=QMessageBox.question(self,'Bersihkan Activity',
            'Hapus seluruh riwayat aktivitas milik akun ini? Aktivitas pengguna lain tidak akan terhapus.',
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if answer != QMessageBox.Yes:
            return
        try:
            query('DELETE FROM activity_logs WHERE actor_id=:u', {'u': self.user['id']}, fetch=False)
            self.activity.clear()
            QMessageBox.information(self,'Activity','Riwayat aktivitas akun ini berhasil dibersihkan.')
        except Exception as e:
            QMessageBox.warning(self,'Activity',f'Riwayat aktivitas gagal dibersihkan: {e}')

    def add_record(self,name):
        if name=='Projects': return self.form_dialog('Projects', [('name','Nama proyek'),('description','Deskripsi'),('category','Kategori'),('priority','Prioritas'),('status','Status proyek'),('start_date','Tanggal mulai YYYY-MM-DD'),('deadline','Tenggat YYYY-MM-DD')])
        if name=='Task Approval': return QMessageBox.information(self,'Daftar Tinjauan','Pilih pengajuan pada tabel, lalu gunakan tombol review di bawah.')
        if name=='Tasks': return self.form_dialog('Tasks',[('project_id','ID Proyek'),('title','Judul tugas'),('description','Deskripsi'),('assignee_id','Penanggung jawab (opsional)'),('priority','Prioritas'),('status','Status tugas'),('deadline','Tenggat YYYY-MM-DD')])
        if name=='Team': return self.form_dialog('Team',[('project_id','ID Proyek'),('nim','NIM anggota')])
        if name=='Timeline': return self.form_dialog('Timeline',[('project_id','ID Proyek'),('title','Nama tonggak'),('description','Deskripsi'),('due_date','Tanggal YYYY-MM-DD'),('status','Akan Datang/Dikerjakan/Selesai')])
        if name=='Team Chat': return self.form_dialog('Team Chat',[('project_id','ID Proyek'),('message','Pesan')])
        if name=='File Sharing': return self.upload_file()
        if name=='Meetings': return self.form_dialog('Meetings',[('project_id','ID Proyek'),('title','Nama rapat'),('agenda','Agenda'),('meeting_date','Tanggal YYYY-MM-DD'),('start_time','Mulai HH:MM:SS'),('end_time','Selesai HH:MM:SS'),('location','Lokasi'),('meeting_link','Tautan rapat')])
        if name=='Notifications': return self.form_dialog('Notifications',[('category','Kategori'),('title','Judul'),('message','Isi reminder')])
        if name=='Reports': return self.generate_report()

    def form_dialog(self,kind,fields,record=None):
        d=QDialog(self); d.setWindowTitle(('Ubah ' if record else 'Buat ')+self.page_title(kind)); d.resize(480,520); lay=QVBoxLayout(d); form=QFormLayout(); inputs={}
        for key,label in fields:
            choices=None
            if key=='priority':
                choices=[('Rendah','Low'),('Sedang','Medium'),('Tinggi','High'),('Mendesak','Urgent')]
            elif key=='status' and kind=='Projects':
                choices=[('Perencanaan','Planning'),('Aktif','Active'),('Ditunda','On Hold'),('Selesai','Completed')]
            elif key=='status' and kind=='Tasks':
                choices=[('Belum dikerjakan','To Do'),('Sedang dikerjakan','In Progress'),('Ditinjau','Review'),('Selesai','Completed'),('Dibatalkan','Cancelled')]
            elif key=='status' and kind=='Timeline':
                choices=[('Akan datang','Upcoming'),('Sedang dikerjakan','In Progress'),('Selesai','Completed')]
            if choices:
                x=QComboBox()
                for display,value in choices: x.addItem(display,value)
                if record and record.get(key) is not None:
                    idx=x.findData(record.get(key)); x.setCurrentIndex(max(0,idx))
            elif key=='project_id':
                x=QComboBox()
                prows=query('SELECT id,name FROM projects ORDER BY name')
                for item in prows: x.addItem(f"{item['name']}  ·  #{item['id']}",item['id'])
                if record and record.get(key) is not None:
                    idx=x.findData(record.get(key)); x.setCurrentIndex(max(0,idx))
            elif key=='assignee_id':
                x=QComboBox(); x.addItem('Belum ditentukan',None)
                for item in query('SELECT id,full_name FROM users WHERE is_active=1 ORDER BY full_name'):
                    x.addItem(item['full_name'],item['id'])
                if record and record.get(key) is not None:
                    idx=x.findData(record.get(key)); x.setCurrentIndex(max(0,idx))
            else:
                x=QLineEdit(str((record or {}).get(key,'') or '')); x.setPlaceholderText(label)
            inputs[key]=x; form.addRow(label,x)
        lay.addLayout(form); btn=QPushButton('Simpan Perubahan' if record else 'Simpan'); btn.setObjectName('Primary'); lay.addWidget(btn)
        def save():
            try:
                v={k:(x.currentData() if isinstance(x,QComboBox) else x.text().strip()) for k,x in inputs.items()}
                if kind=='Projects':
                    if not v['name']: raise ValueError('Nama proyek wajib diisi.')
                    if record:
                        query('UPDATE projects SET name=:name,description=:description,category=:category,priority=:priority,status=:status,start_date=NULLIF(:start_date,\'\'),deadline=NULLIF(:deadline,\'\') WHERE id=:id',{**v,'id':record['id']},fetch=False)
                    else:
                        pid=insert('INSERT INTO projects(name,description,category,leader_id,priority,status,start_date,deadline) VALUES(:name,:description,:category,:uid,:priority,:status,NULLIF(:start_date,\'\'),NULLIF(:deadline,\'\'))',{**v,'uid':self.user['id']})
                        insert("INSERT INTO project_members(project_id,user_id,project_role) VALUES(:p,:u,'Leader')",{'p':pid,'u':self.user['id']})
                        self.log('Proyek dibuat',pid,v['name'])
                elif kind=='Tasks':
                    if not v['title']: raise ValueError('Judul tugas wajib diisi.')
                    params={**v,'uid':self.user['id']}
                    if record:
                        query('UPDATE tasks SET project_id=:project_id,title=:title,description=:description,assignee_id=:assignee_id,priority=:priority,status=:status,deadline=NULLIF(:deadline,\'\') WHERE id=:id',{**v,'id':record['id']},fetch=False)
                    else:
                        query('INSERT INTO tasks(project_id,title,description,assignee_id,created_by,priority,status,deadline) VALUES(:project_id,:title,:description,:assignee_id,:uid,:priority,:status,NULLIF(:deadline,\'\'))',params,fetch=False)
                        self.log('Tugas dibuat',int(v['project_id']),v['title'])
                elif kind=='Timeline':
                    if record: query('UPDATE milestones SET project_id=:project_id,title=:title,description=:description,due_date=NULLIF(:due_date,\'\'),status=:status WHERE id=:id',{**v,'id':record['id']},fetch=False)
                    else: query('INSERT INTO milestones(project_id,title,description,due_date,status) VALUES(:project_id,:title,:description,NULLIF(:due_date,\'\'),:status)',v,fetch=False)
                elif kind=='Meetings':
                    params={**v,'uid':self.user['id']}
                    if record: query('UPDATE meetings SET project_id=:project_id,title=:title,agenda=:agenda,meeting_date=:meeting_date,start_time=NULLIF(:start_time,\'\'),end_time=NULLIF(:end_time,\'\'),location=:location,meeting_link=:meeting_link WHERE id=:id',{**v,'id':record['id']},fetch=False)
                    else: query('INSERT INTO meetings(project_id,title,agenda,meeting_date,start_time,end_time,location,meeting_link,created_by) VALUES(:project_id,:title,:agenda,:meeting_date,NULLIF(:start_time,\'\'),NULLIF(:end_time,\'\'),:location,:meeting_link,:uid)',params,fetch=False)
                elif kind=='Notifications':
                    if record: query('UPDATE notifications SET category=:category,title=:title,message=:message WHERE id=:id AND user_id=:u',{**v,'id':record['id'],'u':self.user['id']},fetch=False)
                    else: query('INSERT INTO notifications(user_id,category,title,message) VALUES(:u,:c,:t,:m)',{'u':self.user['id'],'c':v['category'],'t':v['title'],'m':v['message']},fetch=False)
                elif kind=='Team':
                    u=query('SELECT id FROM users WHERE nim=:nim AND is_active=1',{'nim':v['nim']})
                    if not u: raise ValueError('NIM tidak ditemukan.')
                    p=query('SELECT leader_id FROM projects WHERE id=:p',{'p':v['project_id']})
                    if not p or (self.user['role_name']!='Admin' and p[0]['leader_id']!=self.user['id']): raise ValueError('Hanya Admin atau Ketua Proyek yang dapat menambah anggota.')
                    insert("INSERT INTO project_members(project_id,user_id,project_role) VALUES(:p,:u,'Member')",{'p':v['project_id'],'u':u[0]['id']})
                elif kind=='Timeline': insert('INSERT INTO milestones(project_id,title,description,due_date,status) VALUES(:project_id,:title,:description,:due_date,:status)',v)
                elif kind=='Team Chat':
                    if not v.get('message','').strip(): raise ValueError('Pesan tidak boleh kosong.')
                    project=query('SELECT id FROM projects WHERE id=:p',{'p':v['project_id']})
                    if not project: raise ValueError('Proyek tidak ditemukan.')
                    rooms=query('SELECT id FROM chat_rooms WHERE project_id=:p ORDER BY id LIMIT 1',{'p':v['project_id']})
                    room=rooms[0]['id'] if rooms else insert("INSERT INTO chat_rooms(project_id,title) VALUES(:p,'Umum')",{'p':v['project_id']})
                    # Tambahkan seluruh anggota proyek ke ruang obrolan; abaikan jika sudah terdaftar.
                    members=query('SELECT user_id FROM project_members WHERE project_id=:p',{'p':v['project_id']})
                    for member in members:
                        query('INSERT IGNORE INTO chat_room_members(room_id,user_id) VALUES(:r,:u)',{'r':room,'u':member['user_id']},fetch=False)
                    query('INSERT IGNORE INTO chat_room_members(room_id,user_id) VALUES(:r,:u)',{'r':room,'u':self.user['id']},fetch=False)
                    insert('INSERT INTO chat_messages(room_id,user_id,message) VALUES(:r,:u,:m)',{'r':room,'u':self.user['id'],'m':v['message'].strip()})
                    self.last_chat_room=room
                elif kind=='Meetings': insert('INSERT INTO meetings(project_id,title,agenda,meeting_date,start_time,end_time,location,meeting_link,created_by) VALUES(:project_id,:title,:agenda,:meeting_date,NULLIF(:start_time,\'\'),NULLIF(:end_time,\'\'),:location,:meeting_link,:uid)',{**v,'uid':self.user['id']})
                elif kind=='Notifications': insert('INSERT INTO notifications(user_id,category,title,message) VALUES(:u,:c,:t,:m)',{'u':self.user['id'],'c':v['category'],'t':v['title'],'m':v['message']})
                d.accept(); self.refresh_page(kind);
                if kind=='Team Chat': self.refresh_chat_rooms()
                else: QMessageBox.information(self,'Berhasil','Perubahan berhasil disimpan.')
            except Exception as e: QMessageBox.warning(d,'Tidak dapat menyimpan',str(e))
        btn.clicked.connect(save); d.exec()

    def log(self,action,project_id,details):
        insert('INSERT INTO activity_logs(actor_id,project_id,entity_type,action,details) VALUES(:u,:p,:e,:a,:d)',{'u':self.user['id'],'p':project_id,'e':'workspace','a':action,'d':details})

    def select_table_row(self,name,row):
        """Select a complete table row from any cell or the row-number gutter."""
        t=self.table(name)
        if row < 0 or row >= t.rowCount():
            self._selected_ids.pop(name,None)
            return
        t.blockSignals(True)
        try:
            t.setCurrentCell(row,0)
            t.selectRow(row)
        finally:
            t.blockSignals(False)
        self.remember_selection(name,row)
        t.setFocus(Qt.MouseFocusReason)

    def remember_selection(self,name,row):
        t=self.table(name)
        if row < 0 or row >= t.rowCount() or not t.item(row,0):
            self._selected_ids.pop(name,None)
            return
        item=t.item(row,0)
        value=item.data(Qt.ItemDataRole.UserRole)
        if value is None or str(value).strip()=='':
            value=item.text()
        try:
            self._selected_ids[name]=int(value)
        except (TypeError,ValueError):
            self._selected_ids.pop(name,None)

    def remember_current_selection(self,name):
        t=self.table(name)
        row=t.currentRow()
        if row < 0:
            selected=t.selectionModel().selectedRows() if t.selectionModel() else []
            if selected:
                row=selected[0].row()
            elif t.selectedItems():
                row=t.selectedItems()[0].row()
        if row >= 0:
            self.remember_selection(name,row)

    def selected_id(self,name):
        t=self.table(name)
        row=t.currentRow()
        if row < 0:
            selected=t.selectionModel().selectedRows() if t.selectionModel() else []
            if selected:
                row=selected[0].row()
            elif t.selectedItems():
                row=t.selectedItems()[0].row()
        if row >= 0 and row < t.rowCount() and t.item(row,0):
            item=t.item(row,0)
            value=item.data(Qt.ItemDataRole.UserRole)
            if value is None or str(value).strip()=='':
                value=item.text()
            try:
                selected=int(value)
                self._selected_ids[name]=selected
                return selected
            except (TypeError,ValueError):
                pass
        cached=self._selected_ids.get(name)
        if cached is not None:
            for r in range(t.rowCount()):
                item=t.item(r,0)
                if item:
                    value=item.data(Qt.ItemDataRole.UserRole)
                    if value is None or str(value).strip()=='':
                        value=item.text()
                    try:
                        if int(value)==int(cached):
                            return int(cached)
                    except (TypeError,ValueError):
                        continue
        return None

    def require_selection(self,name,action='melanjutkan'):
        if self.selected_id(name) is None:
            QMessageBox.information(self,'Pilih data',f'Klik satu baris pada tabel {self.page_title(name)} terlebih dahulu untuk {action}.')
            t=self.table(name); t.setFocus()
            return False
        return True
    def edit_selected(self,name):
        selected=self.selected_id(name)
        if selected is None:
            self.require_selection(name,'mengubah data')
            return
        configs={
            'Projects':('projects',[('name','Nama proyek'),('description','Deskripsi'),('category','Kategori'),('priority','Prioritas'),('status','Status'),('start_date','Tanggal mulai YYYY-MM-DD'),('deadline','Tenggat YYYY-MM-DD')]),
            'Tasks':('tasks',[('project_id','Proyek'),('title','Judul tugas'),('description','Deskripsi'),('assignee_id','Penanggung jawab'),('priority','Prioritas'),('status','Status'),('deadline','Tenggat YYYY-MM-DD')]),
            'Timeline':('milestones',[('project_id','Proyek'),('title','Nama tonggak'),('description','Deskripsi'),('due_date','Tanggal YYYY-MM-DD'),('status','Status')]),
            'Meetings':('meetings',[('project_id','Proyek'),('title','Nama rapat'),('agenda','Agenda'),('meeting_date','Tanggal YYYY-MM-DD'),('start_time','Mulai HH:MM:SS'),('end_time','Selesai HH:MM:SS'),('location','Lokasi'),('meeting_link','Tautan rapat')]),
            'Notifications':('notifications',[('category','Kategori'),('title','Judul'),('message','Pesan')]),
        }
        if name not in configs:
            QMessageBox.information(self,'Ubah data','Fitur ubah belum tersedia untuk modul ini.')
            return
        table,fields=configs[name]
        try:
            row=query(f'SELECT * FROM {table} WHERE id=:id',{'id':selected})
            if not row:
                QMessageBox.warning(self,'Ubah data','Data yang dipilih tidak ditemukan.')
                return
            record=dict(row[0])
            # Notifications are private to the current user.
            if name=='Notifications' and record.get('user_id')!=self.user['id']:
                QMessageBox.warning(self,'Akses','Kamu hanya dapat mengubah notifikasi milik akunmu.')
                return
            self.form_dialog(name,fields,record)
        except Exception as e:
            QMessageBox.warning(self,'Ubah data',str(e))

    def delete_selected(self,name):
        pid=self.selected_id(name)
        if pid is None:
            self.require_selection(name,'menghapus data'); return
        if QMessageBox.question(self,'Konfirmasi','Hapus data yang dipilih?') != QMessageBox.StandardButton.Yes: return
        table={'Projects':'projects','Tasks':'tasks','Timeline':'milestones','Meetings':'meetings','Notifications':'notifications','Reports':'report_history','File Sharing':'files','Task Approval':'task_approvals'}.get(name)
        if not table:
            QMessageBox.information(self,'Info','Penghapusan untuk modul ini belum tersedia.'); return
        try:
            if name=='Tasks':
                for child in ('task_comments','task_subtasks','task_approvals'):
                    query(f'DELETE FROM {child} WHERE task_id=:id',{'id':pid},fetch=False)
            elif name=='Meetings':
                query('DELETE FROM meeting_notes WHERE meeting_id=:id',{'id':pid},fetch=False)
                query('DELETE FROM meeting_attendees WHERE meeting_id=:id',{'id':pid},fetch=False)
            elif name=='Projects':
                query('DELETE FROM task_comments WHERE task_id IN (SELECT id FROM tasks WHERE project_id=:id)',{'id':pid},fetch=False)
                query('DELETE FROM task_subtasks WHERE task_id IN (SELECT id FROM tasks WHERE project_id=:id)',{'id':pid},fetch=False)
                query('DELETE FROM task_approvals WHERE task_id IN (SELECT id FROM tasks WHERE project_id=:id)',{'id':pid},fetch=False)
                query('DELETE FROM meeting_notes WHERE meeting_id IN (SELECT id FROM meetings WHERE project_id=:id)',{'id':pid},fetch=False)
                query('DELETE FROM meeting_attendees WHERE meeting_id IN (SELECT id FROM meetings WHERE project_id=:id)',{'id':pid},fetch=False)
            params={'id':pid,'u':self.user['id']} if name=='Notifications' else {'id':pid}
            where=' WHERE id=:id'+(' AND user_id=:u' if name=='Notifications' else '')
            affected=query(f'DELETE FROM {table}'+where,params,fetch=False)
            if name=='Projects' and affected:
                # Never renumber live project IDs: tasks, chat rooms, files, and
                # memberships reference them. Reuse 1 only when the table is empty.
                next_id=int(query('SELECT COALESCE(MAX(id),0)+1 AS next_id FROM projects')[0]['next_id'])
                query(f'ALTER TABLE projects AUTO_INCREMENT = {max(1,next_id)}',fetch=False)
            self._selected_ids.pop(name,None)
            if affected == 0: QMessageBox.warning(self,'Hapus data','Data tidak ditemukan atau kamu tidak memiliki izin menghapusnya.')
            else: QMessageBox.information(self,'Berhasil','Data berhasil dihapus.')
            self.refresh_page(name)
        except Exception as e:
            QMessageBox.warning(self,'Delete gagal',f'Data belum terhapus. Detail database:\n\n{e}')
    def filter_table(self,name,text):
        if not hasattr(self,'table_'+self.key(name)): return
        t=self.table(name)
        for r in range(t.rowCount()):
            t.setRowHidden(r, bool(text) and not any(text.lower() in (t.item(r,c).text().lower() if t.item(r,c) else '') for c in range(t.columnCount())))

    def submit_approval(self):
        tid=self.selected_id('Tasks')
        if not tid:
            self.require_selection('Tasks','mengajukan tugas'); return
        task=query('SELECT id,title,status FROM tasks WHERE id=:t',{'t':tid})
        if not task:
            QMessageBox.warning(self,'Ajukan tugas','Tugas yang dipilih tidak ditemukan. Muat ulang tabel.'); return
        existing=query("SELECT id FROM task_approvals WHERE task_id=:t AND status='Pending'",{'t':tid})
        if existing:
            QMessageBox.information(self,'Ajukan tugas','Tugas ini sudah menunggu tinjauan.'); return
        d=QDialog(self); d.setWindowTitle('Ajukan tugas untuk ditinjau'); d.resize(480,300)
        f=QFormLayout(d); evidence=QTextEdit(); evidence.setPlaceholderText('Tambahkan bukti atau catatan tugas...')
        f.addRow('Bukti / Catatan',evidence); buttons=QDialogButtonBox(QDialogButtonBox.Ok|QDialogButtonBox.Cancel); buttons.button(QDialogButtonBox.Ok).setText('Ajukan'); buttons.button(QDialogButtonBox.Cancel).setText('Batal'); f.addRow(buttons)
        def go():
            try:
                insert("INSERT INTO task_approvals(task_id,submitted_by,status,evidence) VALUES(:t,:u,'Pending',:e)",{'t':tid,'u':self.user['id'],'e':evidence.toPlainText().strip()})
                query("UPDATE tasks SET status='Review' WHERE id=:t",{'t':tid},fetch=False)
                d.accept(); self.refresh_page('Tasks'); self.refresh_page('Task Approval')
                QMessageBox.information(self,'Berhasil','Tugas berhasil diajukan untuk ditinjau.')
            except Exception as e:
                QMessageBox.warning(d,'Pengajuan gagal',f'Tugas belum berhasil diajukan.\n\nDetail: {e}')
        buttons.accepted.connect(go); buttons.rejected.connect(d.reject); d.exec()
    def add_comment(self):
        tid=self.selected_id('Tasks')
        if not tid:
            self.require_selection('Tasks','menambahkan komentar')
            return
        text,ok=QInputDialog.getMultiLineText(self,'Komentar tugas','Komentar:')
        if ok and text.strip():
            try:
                insert('INSERT INTO task_comments(task_id,user_id,comment) VALUES(:t,:u,:c)',{'t':tid,'u':self.user['id'],'c':text})
                QMessageBox.information(self,'Komentar','Komentar berhasil ditambahkan.')
            except Exception as e: QMessageBox.warning(self,'Komentar gagal',str(e))
    def review_approval(self,status):
        aid=self.selected_id('Task Approval')
        if not aid:
            self.require_selection('Task Approval','meninjau tugas')
            return
        note,ok=QInputDialog.getMultiLineText(self,'Tinjau tugas','Catatan tinjauan (opsional):')
        if not ok:return
        rows=query('SELECT a.task_id,p.leader_id FROM task_approvals a JOIN tasks t ON t.id=a.task_id JOIN projects p ON p.id=t.project_id WHERE a.id=:i',{'i':aid})
        if not rows:return
        if self.user['role_name']!='Admin' and rows[0]['leader_id']!=self.user['id']:
            QMessageBox.warning(self,'Akses','Hanya Ketua Proyek atau Admin yang dapat meninjau.'); return
        query('UPDATE task_approvals SET status=:s,reviewed_by=:u,review_note=:n,reviewed_at=NOW() WHERE id=:i',{'s':status,'u':self.user['id'],'n':note,'i':aid},fetch=False)
        if status=='Approved': query("UPDATE tasks SET status='Completed',completed_at=NOW() WHERE id=:t",{'t':rows[0]['task_id']},fetch=False)
        else: query("UPDATE tasks SET status='In Progress' WHERE id=:t",{'t':rows[0]['task_id']},fetch=False)
        self.refresh_page('Task Approval'); self.refresh_page('Tasks')

    def mark_all_read(self): query('UPDATE notifications SET is_read=1 WHERE user_id=:u',{'u':self.user['id']},fetch=False); self.refresh_page('Notifications')

    def create_chat_room(self):
        projects=query("""SELECT DISTINCT p.id,p.name FROM projects p
                         LEFT JOIN project_members pm ON pm.project_id=p.id AND pm.user_id=:u
                         WHERE p.leader_id=:u OR pm.user_id=:u ORDER BY p.name""",
                        {'u':self.user['id']})
        if not projects:
            QMessageBox.information(self,'Create Room','You need to be a member of a project before creating a chat room.')
            return
        d=QDialog(self); d.setWindowTitle('Create Chat Room'); d.resize(430,250)
        lay=QVBoxLayout(d); form=QFormLayout()
        title=QLineEdit(); title.setPlaceholderText('e.g. UI Design Team')
        project=QComboBox()
        for p in projects: project.addItem(p['name'],int(p['id']))
        form.addRow('Room Name',title); form.addRow('Project',project); lay.addLayout(form)
        note=self.label('A room bubble will appear in the list on the left.','Muted'); lay.addWidget(note)
        create=QPushButton('Create Room'); create.setObjectName('Primary'); lay.addWidget(create)
        def save():
            room_title=title.text().strip()
            project_id=project.currentData()
            if not room_title:
                QMessageBox.warning(d,'Create Room','Please enter a room name.'); return
            if project_id is None:
                QMessageBox.warning(d,'Create Room','Please select a project.'); return
            try:
                rid=insert("INSERT INTO chat_rooms(project_id,title,room_type) VALUES(:p,:t,'Group')",
                           {'p':int(project_id),'t':room_title})
                if not rid:
                    raise RuntimeError('Database did not return the new room ID.')
                # Add the creator, project leader, and every project member explicitly.
                # This avoids INSERT...SELECT compatibility issues across MySQL setups.
                member_rows=query("SELECT leader_id AS user_id FROM projects WHERE id=:p AND leader_id IS NOT NULL "
                                  "UNION SELECT user_id FROM project_members WHERE project_id=:p",
                                  {'p':int(project_id)})
                member_ids={int(self.user['id'])}
                member_ids.update(int(row['user_id']) for row in member_rows if row.get('user_id') is not None)
                for member_id in member_ids:
                    query('INSERT IGNORE INTO chat_room_members(room_id,user_id) VALUES(:r,:u)',
                          {'r':int(rid),'u':member_id},fetch=False)
                # Verify that the new room is visible to the creator before closing the dialog.
                visible=query("SELECT r.id FROM chat_rooms r WHERE r.id=:r AND r.project_id=:p",
                              {'r':int(rid),'p':int(project_id)})
                if not visible:
                    raise RuntimeError('The room was saved but could not be found again.')
                self.last_chat_room=int(rid)
                d.accept()
                self.refresh_chat_rooms()
                if self.chat_rooms.count()==0:
                    raise RuntimeError('Room tersimpan, tetapi belum muncul pada daftar. Periksa keanggotaan proyek dan tabel chat_room_members.')
                if self.current_room != int(rid):
                    raise RuntimeError('Room tersimpan, tetapi belum berhasil dibuka. Pilih room dari daftar untuk membukanya.')
            except Exception as e:
                QMessageBox.critical(d,'Create Room',f'Room could not be created or displayed:\n{e}')
        create.clicked.connect(save); d.exec()

    def refresh_chat_rooms(self):
        self.chat_rooms.clear(); self.current_room=None
        rows=query("""SELECT DISTINCT r.id,r.title,
                      COALESCE(g.name,p.name,'Group Chat') AS name,r.morphia_group_id
                      FROM chat_rooms r
                      LEFT JOIN projects p ON p.id=r.project_id
                      LEFT JOIN morphia_groups g ON g.id=r.morphia_group_id
                      WHERE EXISTS (SELECT 1 FROM chat_room_members rm
                                    WHERE rm.room_id=r.id AND rm.user_id=:u)
                         OR p.leader_id=:u
                         OR EXISTS (SELECT 1 FROM project_members pm
                                    WHERE pm.project_id=r.project_id AND pm.user_id=:u)
                         OR EXISTS (SELECT 1 FROM morphia_group_members gm
                                    WHERE gm.group_id=r.morphia_group_id AND gm.user_id=:u AND gm.status='Active')
                      ORDER BY name,r.title""",{'u':self.user['id']})
        for r in rows:
            item=QListWidgetItem(); item.setData(Qt.UserRole,int(r['id'])); item.setData(Qt.UserRole+1,str(r['title']))
            card=QFrame(); card.setObjectName('RoomBubble')
            card.setStyleSheet("QFrame#RoomBubble { background:rgba(168,85,247,34); border:1px solid rgba(192,132,252,90); border-radius:14px; }")
            line=QHBoxLayout(card); line.setContentsMargins(9,8,9,8); line.setSpacing(9)
            icon=QLabel('👥'); icon.setFixedSize(38,38); icon.setAlignment(Qt.AlignCenter)
            icon.setStyleSheet("background:rgba(168,85,247,90);border:1px solid rgba(221,214,254,130);border-radius:19px;font-size:17px;")
            detail=QVBoxLayout(); detail.setSpacing(2)
            room_title=QLabel(str(r['title'])); room_title.setStyleSheet('font-weight:800;background:transparent;border:0;')
            project_label=QLabel(str(r['name'])); project_label.setStyleSheet('font-size:10px;color:#A78BFA;background:transparent;border:0;')
            detail.addWidget(room_title); detail.addWidget(project_label)
            line.addWidget(icon); line.addLayout(detail,1)
            card.setMinimumHeight(62); card.setMaximumHeight(76); card.adjustSize()
            item.setSizeHint(QSize(0,72)); self.chat_rooms.addItem(item); self.chat_rooms.setItemWidget(item,card)
        self.chat_rooms.update(); self.chat_rooms.repaint()
        if self.chat_rooms.count():
            target=getattr(self,'last_chat_room',None)
            selected=-1
            if target is not None:
                for i in range(self.chat_rooms.count()):
                    if self.chat_rooms.item(i).data(Qt.UserRole)==target:
                        selected=i; break
            self.last_chat_room=None
            self.chat_rooms.setCurrentRow(selected if selected>=0 else 0)
            current=self.chat_rooms.currentItem()
            if current is not None:
                self.load_chat(current)
        else:
            self.chat_messages.clear()
            self.chat_messages.addItem('No message rooms yet. Click + Create Room to start a group conversation.')
    def load_chat(self,item):
        self.chat_messages.clear()
        self.current_room=None
        if not item:return
        rid=item.data(Qt.UserRole)
        if rid is None:return
        self.current_room=int(rid)
        room_info=query('SELECT morphia_group_id FROM chat_rooms WHERE id=:r',{'r':self.current_room})
        group_id=room_info[0].get('morphia_group_id') if room_info else None
        self.current_chat_group_id=int(group_id) if group_id is not None else None
        if hasattr(self,'chat_invite_button'):
            leader=False
            if self.current_chat_group_id:
                roles=query("SELECT role FROM morphia_group_members WHERE group_id=:g AND user_id=:u AND status='Active'",
                            {'g':self.current_chat_group_id,'u':self.user['id']})
                leader=bool(roles and roles[0]['role']=='Group Leader')
            self.chat_invite_button.setVisible(leader)
            if hasattr(self,'chat_members_button'):
                self.chat_members_button.setVisible(bool(self.current_chat_group_id))
            if hasattr(self,'chat_delete_button'):
                self.chat_delete_button.setVisible(bool(self.current_chat_group_id) and leader)
        if hasattr(self,'chat_room_title'):
            self.chat_room_title.setText(item.data(Qt.UserRole+1) or 'Group Conversation')
        try:
            rows=query('SELECT u.id user_id,u.full_name,m.message,m.created_at,up.avatar_path FROM chat_messages m JOIN users u ON u.id=m.user_id LEFT JOIN user_profiles up ON up.user_id=u.id WHERE m.room_id=:r ORDER BY m.created_at,m.id',{'r':self.current_room})
            for r in rows: self.add_chat_bubble(r)
            if not rows:self.chat_messages.addItem('No messages yet. Start the conversation below.')
            self.chat_messages.scrollToBottom()
        except Exception as e:
            QMessageBox.warning(self,'Obrolan Tim',f'Pesan tidak dapat dimuat: {e}')
    def add_chat_bubble(self,record):
        own=int(record['user_id'])==int(self.user['id'])
        item=QListWidgetItem(); widget=QWidget(); row=QHBoxLayout(widget); row.setContentsMargins(8,4,8,4); row.setSpacing(8)
        avatar=QLabel(); avatar.setFixedSize(38,38); avatar.setAlignment(Qt.AlignCenter)
        path=record.get('avatar_path') or os.path.join('storage','avatars',f"user_{record['user_id']}.png")
        if path and os.path.exists(path):
            pix=QPixmap(path).scaled(36,36,Qt.KeepAspectRatioByExpanding,Qt.SmoothTransformation)
            avatar.setPixmap(pix); avatar.setStyleSheet('border-radius:18px;border:1px solid #A78BFA;')
        else:
            initials=''.join(x[0] for x in str(record.get('full_name') or '?').split()[:2]).upper()
            avatar.setText(initials); avatar.setStyleSheet('background:#49366E;color:white;border-radius:19px;font-weight:bold;')
        bubble=QFrame(); bubble.setMaximumWidth(620); bubble.setStyleSheet('QFrame{background:%s;border:1px solid %s;border-radius:14px;}' % (('#3A285E','#9B7BDF') if own else ('#201B35','#51436F')))
        bl=QVBoxLayout(bubble); bl.setContentsMargins(12,8,12,8); bl.setSpacing(4)
        name=QLabel('Kamu' if own else str(record.get('full_name') or 'Pengguna')); name.setStyleSheet('color:#CDBBFF;font-weight:700;border:none;background:transparent;')
        message=QLabel(str(record.get('message') or '')); message.setWordWrap(True); message.setTextInteractionFlags(Qt.TextSelectableByMouse); message.setStyleSheet('color:#F4F0FF;border:none;background:transparent;font-size:13px;')
        timestamp=QLabel(str(record.get('created_at') or '')); timestamp.setStyleSheet('color:#AFA4C8;font-size:10px;border:none;background:transparent;')
        bl.addWidget(name); bl.addWidget(message); bl.addWidget(timestamp,alignment=Qt.AlignRight)
        if own: row.addStretch(); row.addWidget(bubble); row.addWidget(avatar)
        else: row.addWidget(avatar); row.addWidget(bubble); row.addStretch()
        widget.setMinimumHeight(62)
        widget.adjustSize()
        item.setSizeHint(QSize(0,max(68,widget.sizeHint().height())))
        self.chat_messages.addItem(item)
        self.chat_messages.setItemWidget(item,widget)

    def invite_friends_from_chat(self):
        group_id=getattr(self,'current_chat_group_id',None)
        if not group_id:
            QMessageBox.information(self,'Invite Friends','Undangan teman tersedia untuk ruang chat yang terhubung ke My Groups.')
            return
        self.current_group_id=group_id
        self.invite_group_member()
        self.ensure_group_chat_room(group_id)
        self.refresh_chat_rooms()

    def show_chat_members(self):
        group_id=getattr(self,'current_chat_group_id',None)
        if not group_id: return
        rows=query("""SELECT u.full_name,u.username,u.nim,gm.role,gm.joined_at
                     FROM morphia_group_members gm JOIN users u ON u.id=gm.user_id
                     WHERE gm.group_id=:g AND gm.status='Active'
                     ORDER BY (gm.role='Group Leader') DESC,u.full_name""",{'g':group_id})
        d=QDialog(self); d.setWindowTitle('Group Members'); d.resize(520,420); lay=QVBoxLayout(d)
        lay.addWidget(self.label(f'Anggota grup ({len(rows)})','CardTitle'))
        table=QTableWidget(len(rows),3); table.setHorizontalHeaderLabels(['Nama','Username / NIM','Role']); table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        for i,r in enumerate(rows):
            table.setItem(i,0,QTableWidgetItem(str(r['full_name'])))
            table.setItem(i,1,QTableWidgetItem(f"@{r['username']} · {r['nim']}"))
            table.setItem(i,2,QTableWidgetItem(str(r['role'])))
        lay.addWidget(table)
        close=QPushButton('Tutup'); close.clicked.connect(d.accept); lay.addWidget(close); d.exec()

    def delete_current_group_chat(self):
        group_id=getattr(self,'current_chat_group_id',None)
        room_id=getattr(self,'current_room',None)
        if not group_id or not room_id: return
        leader=query("SELECT role FROM morphia_group_members WHERE group_id=:g AND user_id=:u AND status='Active'",
                     {'g':group_id,'u':self.user['id']})
        if not leader or leader[0]['role']!='Group Leader':
            QMessageBox.warning(self,'Delete Chat','Hanya Group Leader yang dapat menghapus ruang chat grup.'); return
        answer=QMessageBox.question(self,'Delete Group Chat',
            'Hapus ruang chat ini beserta seluruh pesan di dalamnya?\nData My Group dan daftar anggotanya tetap tersimpan. Chat dapat dibuat kembali dari halaman Group Detail.',
            QMessageBox.Yes|QMessageBox.No,QMessageBox.No)
        if answer!=QMessageBox.Yes: return
        try:
            query('UPDATE morphia_groups SET chat_enabled=0 WHERE id=:g',{'g':group_id},fetch=False)
            query('DELETE FROM chat_rooms WHERE id=:r AND morphia_group_id=:g',{'r':room_id,'g':group_id},fetch=False)
            self.current_room=None; self.current_chat_group_id=None
            QMessageBox.information(self,'Delete Chat','Ruang chat dan seluruh pesannya berhasil dihapus. My Group tetap tersedia.')
            self.refresh_chat_rooms()
        except Exception as e:
            QMessageBox.warning(self,'Delete Chat',f'Ruang chat gagal dihapus:\n{e}')

    def recreate_group_chat(self,group_id):
        try:
            query('UPDATE morphia_groups SET chat_enabled=1 WHERE id=:g',{'g':group_id},fetch=False)
            room_id=self.ensure_group_chat_room(group_id)
            self.last_chat_room=room_id
            QMessageBox.information(self,'Group Chat','Ruang chat berhasil dibuat kembali.')
            self.open_page('Team Chat')
        except Exception as e:
            QMessageBox.warning(self,'Group Chat',f'Ruang chat gagal dibuat kembali:\n{e}')

    def send_chat(self):
        room=getattr(self,'current_room',None)
        if not room:
            QMessageBox.information(self,'Obrolan Tim','Pilih ruang obrolan terlebih dahulu.')
            return
        msg=self.chat_input.toPlainText().strip()
        if not msg:
            return
        try:
            insert('INSERT INTO chat_messages(room_id,user_id,message) VALUES(:r,:u,:m)',{'r':room,'u':self.user['id'],'m':msg})
            self.chat_input.clear()
            self.load_chat(self.chat_rooms.currentItem())
        except Exception as e:
            QMessageBox.warning(self,'Obrolan Tim',f'Pesan gagal dikirim: {e}')

    def upload_file(self):
        path,_=QFileDialog.getOpenFileName(self,'Pilih berkas')
        if not path:return
        projs=query('SELECT id,name FROM projects ORDER BY name')
        if not projs: QMessageBox.information(self,'File Sharing','Buat proyek terlebih dahulu.'); return
        names=[p['name'] for p in projs]; chosen,ok=QInputDialog.getItem(self,'Proyek','Simpan pada proyek:',names,0,False)
        if not ok:return
        p=next(x for x in projs if x['name']==chosen); app_root=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))
        folder=os.path.join(app_root,'storage','projects',str(p['id'])); os.makedirs(folder,exist_ok=True)
        dest=os.path.join(folder,os.path.basename(path)); shutil.copy2(path,dest); size=os.path.getsize(dest)
        insert('INSERT INTO files(project_id,uploader_id,name,storage_path,mime_type,size_bytes) VALUES(:p,:u,:n,:s,:m,:z)',{'p':p['id'],'u':self.user['id'],'n':os.path.basename(dest),'s':dest,'m':os.path.splitext(dest)[1].lower(),'z':size})
        self.refresh_page('File Sharing')
    def download_file(self):
        fid=self.selected_id('File Sharing')
        if fid is None:
            self.require_selection('File Sharing','mengunduh berkas'); return
        try:
            records=query('SELECT name,storage_path FROM files WHERE id=:i',{'i':fid})
            if not records:
                QMessageBox.warning(self,'Berkas','Data berkas tidak ditemukan di database.'); return
            record=records[0]; stored=str(record.get('storage_path') or '').strip()
            if not stored:
                QMessageBox.warning(self,'Berkas','Lokasi penyimpanan berkas kosong.'); return
            app_root=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))
            source=stored if os.path.isabs(stored) else os.path.join(app_root,stored)
            source=os.path.normpath(source)
            if not os.path.isfile(source):
                QMessageBox.warning(self,'Berkas tidak ditemukan',f'File fisik tidak ditemukan di lokasi:\n{source}\n\nSilakan unggah ulang berkas tersebut.'); return
            dest,_=QFileDialog.getSaveFileName(self,'Simpan berkas',record.get('name') or os.path.basename(source))
            if not dest: return
            shutil.copy2(source,dest)
            QMessageBox.information(self,'Unduh berhasil',f'Berkas berhasil disimpan ke:\n{dest}')
        except Exception as e:
            QMessageBox.warning(self,'Unduh gagal',f'Berkas tidak berhasil diunduh.\n\nDetail: {e}')
    def refresh_analytics(self):
        uid=self.user['id']
        total=int(query('SELECT COUNT(*) n FROM tasks')[0]['n'] or 0)
        done=int(query("SELECT COUNT(*) n FROM tasks WHERE status='Completed'")[0]['n'] or 0)
        overdue=int(query("SELECT COUNT(*) n FROM tasks WHERE deadline<CURDATE() AND status NOT IN ('Completed','Cancelled')")[0]['n'] or 0)
        progress=round(done*100/total,1) if total else 0
        vals=[str(total),str(done),str(overdue),f'{progress}%']
        for label,val in zip(self.analytics_labels,vals): label.setText(val)

        # Status distribution chart rendered with native Qt progress bars.
        while self.analytics_status_layout.count():
            item=self.analytics_status_layout.takeAt(0)
            if item.widget(): item.widget().deleteLater()
        statuses=query("SELECT status,COUNT(*) total FROM tasks GROUP BY status ORDER BY status")
        palette={'Completed':'#34D399','In Progress':'#A78BFA','Belum dikerjakan':'#60A5FA','To Do':'#60A5FA','Cancelled':'#F87171'}
        for row in statuses:
            count=int(row['total'] or 0); status=str(row['status']); pct=round(count*100/total) if total else 0
            line=QHBoxLayout(); title=QLabel(f'{status}  ({count})'); title.setMinimumWidth(145)
            bar=QProgressBar(); bar.setRange(0,100); bar.setValue(pct); bar.setFormat(f'{pct}%')
            bar.setStyleSheet(f'QProgressBar{{border:1px solid rgba(196,181,253,100);border-radius:7px;text-align:center;color:white;background:rgba(30,20,60,100);}} QProgressBar::chunk{{background:{palette.get(status,"#C084FC")};border-radius:6px;}}')
            line.addWidget(title); line.addWidget(bar,1); self.analytics_status_layout.addLayout(line)
        if not statuses: self.analytics_status_layout.addWidget(self.label('Belum ada data tugas. Tambahkan Tasks untuk melihat statistik.','Muted'))

        while self.analytics_project_layout.count():
            item=self.analytics_project_layout.takeAt(0)
            if item.widget(): item.widget().deleteLater()
        projects=query("SELECT p.name,COUNT(t.id) total,SUM(CASE WHEN t.status='Completed' THEN 1 ELSE 0 END) completed FROM projects p LEFT JOIN tasks t ON t.project_id=p.id GROUP BY p.id,p.name ORDER BY p.name")
        for row in projects:
            count=int(row['total'] or 0); complete=int(row['completed'] or 0); pct=round(complete*100/count) if count else 0
            line=QHBoxLayout(); title=QLabel(str(row['name'])); title.setMinimumWidth(130)
            bar=QProgressBar(); bar.setRange(0,100); bar.setValue(pct); bar.setFormat(f'{complete}/{count} tugas · {pct}%')
            bar.setStyleSheet('QProgressBar{border:1px solid rgba(196,181,253,100);border-radius:7px;text-align:center;color:white;background:rgba(30,20,60,100);} QProgressBar::chunk{background:#C084FC;border-radius:6px;}')
            line.addWidget(title); line.addWidget(bar,1); self.analytics_project_layout.addLayout(line)
        if not projects: self.analytics_project_layout.addWidget(self.label('Belum ada proyek untuk dianalisis.','Muted'))

        self.analytics_table.setColumnCount(5)
        self.analytics_table.setHorizontalHeaderLabels(['Proyek','Total Tasks','Completed','Belum Selesai','Progres'])
        self.analytics_table.setRowCount(len(projects))
        for i,row in enumerate(projects):
            count=int(row['total'] or 0); complete=int(row['completed'] or 0)
            values=[row['name'],count,complete,max(0,count-complete),f'{round(complete*100/count) if count else 0}%']
            for j,value in enumerate(values): self.analytics_table.setItem(i,j,QTableWidgetItem(str(value)))
        self.analytics_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

    def chat_room_context_menu(self, position):
        item=self.chat_rooms.itemAt(position)
        if item is None: return
        self.chat_rooms.setCurrentItem(item)
        room_id=int(item.data(Qt.UserRole))
        info=query('SELECT morphia_group_id FROM chat_rooms WHERE id=:r',{'r':room_id})
        group_id=info[0].get('morphia_group_id') if info else None
        menu=QMenu(self)
        remove_action=menu.addAction('Hapus dari daftar saya')
        delete_action=None
        is_leader=False
        if group_id:
            roles=query("SELECT role FROM morphia_group_members WHERE group_id=:g AND user_id=:u AND status='Active'",{'g':group_id,'u':self.user['id']})
            is_leader=bool(roles and roles[0]['role']=='Group Leader')
        if is_leader:
            delete_action=menu.addAction('Hapus Group Chat untuk semua anggota')
        chosen=menu.exec(self.chat_rooms.mapToGlobal(position))
        if chosen==remove_action:
            query('DELETE FROM chat_room_members WHERE room_id=:r AND user_id=:u',{'r':room_id,'u':self.user['id']},fetch=False)
            self.current_room=None; self.refresh_chat_rooms()
        elif delete_action is not None and chosen==delete_action:
            self.delete_group_chat_by_ids(group_id,room_id)

    def delete_group_chat_by_ids(self, group_id, room_id):
        answer=QMessageBox.question(self,'Hapus Group Chat','Hapus ruang chat dan seluruh pesannya untuk semua anggota? My Group dan anggotanya tetap tersimpan.',QMessageBox.Yes|QMessageBox.No,QMessageBox.No)
        if answer!=QMessageBox.Yes: return
        try:
            query('UPDATE morphia_groups SET chat_enabled=0 WHERE id=:g',{'g':group_id},fetch=False)
            query('DELETE FROM chat_rooms WHERE id=:r AND morphia_group_id=:g',{'r':room_id,'g':group_id},fetch=False)
            self.current_room=None; self.current_chat_group_id=None
            self.refresh_chat_rooms()
            QMessageBox.information(self,'Group Chat','Group Chat berhasil dihapus.')
        except Exception as e:
            QMessageBox.warning(self,'Group Chat',f'Group Chat gagal dihapus: {e}')

    def generate_report(self):
        name,ok=QInputDialog.getText(self, 'Create Report','Nama laporan:')
        if not ok or not name.strip():return
        rows=query('SELECT p.name project,t.title task,t.status,t.priority,t.deadline FROM tasks t JOIN projects p ON p.id=t.project_id ORDER BY p.name,t.deadline')
        suggested=name.strip().replace(' ','_')+'.xlsx'
        path,_=QFileDialog.getSaveFileName(self,'Simpan laporan Excel',suggested,'Excel Workbook (*.xlsx)')
        if not path:return
        if not path.lower().endswith('.xlsx'): path += '.xlsx'
        try:
            import pandas as pd
            pd.DataFrame(rows).to_excel(path,index=False)
            insert('INSERT INTO report_history(user_id,report_name,report_type,file_path) VALUES(:u,:n,\'Task Completion\',:p)',{'u':self.user['id'],'n':name,'p':path})
            QMessageBox.information(self,'Laporan','Laporan berhasil disimpan ke:\\n'+path); self.refresh_page('Reports')
        except Exception as e: QMessageBox.warning(self,'Laporan',str(e))
    def export_report(self,fmt):
        try:
            rows=query('SELECT p.name project,t.title task,t.status,t.priority,t.deadline FROM tasks t JOIN projects p ON p.id=t.project_id ORDER BY p.name,t.deadline')
            ext='pdf' if fmt=='pdf' else 'xlsx'
            file_filter='PDF (*.pdf)' if fmt=='pdf' else 'Excel Workbook (*.xlsx)'
            path,_=QFileDialog.getSaveFileName(self,'Pilih lokasi penyimpanan laporan','morphia_task_report.'+ext,file_filter)
            if not path:
                return
            path=os.path.abspath(os.path.expanduser(path))
            if not path.lower().endswith('.'+ext):
                path += '.'+ext
            folder=os.path.dirname(path)
            os.makedirs(folder,exist_ok=True)
            if fmt=='xlsx':
                import pandas as pd
                pd.DataFrame(rows,columns=['project','task','status','priority','deadline']).to_excel(path,index=False,engine='openpyxl')
            else:
                from reportlab.lib.pagesizes import A4
                from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle
                from reportlab.lib import colors
                from reportlab.lib.styles import getSampleStyleSheet
                doc=SimpleDocTemplate(path,pagesize=A4)
                st=getSampleStyleSheet()
                data=[['Proyek','Tugas','Status','Prioritas','Tenggat']]+[[str(x.get(k) or '') for k in ['project','task','status','priority','deadline']] for x in rows]
                tab=Table(data,repeatRows=1)
                tab.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#5B3B91')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('GRID',(0,0),(-1,-1),.3,colors.grey),('FONTSIZE',(0,0),(-1,-1),8)]))
                doc.build([Paragraph('MORPHIA — Laporan Tugas',st['Title']),Spacer(1,16),tab])
            if not os.path.isfile(path) or os.path.getsize(path)==0:
                raise RuntimeError('File laporan tidak ditemukan atau ukurannya kosong setelah proses ekspor.')
            insert('INSERT INTO report_history(user_id,report_name,report_type,file_path) VALUES(:u,:n,:t,:p)',
                   {'u':self.user['id'],'n':os.path.basename(path),'t':ext.upper(),'p':path})
            self.refresh_page('Reports')
            box=QMessageBox(self); box.setWindowTitle('Ekspor Berhasil')
            box.setText('File benar-benar sudah dibuat dan tersimpan:')
            box.setInformativeText(path)
            open_button=box.addButton('Buka Folder',QMessageBox.ActionRole)
            box.addButton(QMessageBox.Ok)
            box.exec()
            if box.clickedButton()==open_button:
                QDesktopServices.openUrl(QUrl.fromLocalFile(folder))
        except Exception as e:
            QMessageBox.warning(self,'Ekspor Gagal',f'Laporan tidak berhasil disimpan.\n\n{e}')

    def circular_avatar_pixmap(self, path, size):
        """Load an avatar as a centered square crop clipped to a true circle."""
        source=QPixmap(path)
        if source.isNull():
            return QPixmap()
        side=min(source.width(),source.height())
        x=(source.width()-side)//2; y=(source.height()-side)//2
        cropped=source.copy(x,y,side,side).scaled(size,size,Qt.IgnoreAspectRatio,Qt.SmoothTransformation)
        result=QPixmap(size,size)
        result.fill(Qt.GlobalColor.transparent)
        painter=QPainter(result)
        painter.setRenderHint(QPainter.Antialiasing,True)
        painter.setRenderHint(QPainter.SmoothPixmapTransform,True)
        path_shape=QPainterPath(); path_shape.addEllipse(0,0,size,size)
        painter.setClipPath(path_shape)
        painter.drawPixmap(0,0,cropped)
        painter.end()
        return result

    def avatar_path(self):
        # Simpan foto di folder project agar lokasi file tidak berubah saat app
        # dijalankan dari shortcut atau working directory yang berbeda.
        base_dir=os.path.dirname(os.path.dirname(__file__))
        folder=os.path.join(base_dir,'storage','avatars')
        os.makedirs(folder,exist_ok=True)
        return os.path.join(folder,f"user_{self.user['id']}.png")

    def update_header_avatar(self):
        avatar=getattr(self,'header_avatar',None)
        if avatar is None:
            return
        path=self.avatar_path()
        if os.path.exists(path):
            pix=QPixmap(path)
            if not pix.isNull():
                avatar.setPixmap(self.circular_avatar_pixmap(path,42))
                avatar.setText('')
                return
        initials=''.join(part[0] for part in self.user.get('full_name','M').split()[:2]).upper()
        avatar.setPixmap(QPixmap())
        avatar.setText(initials or 'M')

    def load_avatar_preview(self):
        path=self.avatar_path()
        if os.path.exists(path):
            self.avatar_preview.setPixmap(self.circular_avatar_pixmap(path,128))
        else:
            initials=''.join(part[0] for part in self.user.get('full_name','M').split()[:2]).upper()
            self.avatar_preview.setText(initials or 'M')

    def choose_avatar(self):
        path,_=QFileDialog.getOpenFileName(self,'Pilih foto profil','','Gambar (*.png *.jpg *.jpeg *.webp *.bmp)')
        if not path: return
        try:
            source=Image.open(path).convert('RGB')
            dlg=QDialog(self); dlg.setWindowTitle('Sesuaikan Bingkai Foto Profil'); dlg.resize(500,570)
            layout=QVBoxLayout(dlg); preview=QLabel(); preview.setFixedSize(300,300); preview.setAlignment(Qt.AlignCenter)
            preview.setStyleSheet('border:2px solid #A77BFF;border-radius:150px;background:#17112D;')
            zoom=QSlider(Qt.Horizontal); zoom.setRange(100,300); zoom.setValue(100)
            layout.addWidget(QLabel('Geser zoom untuk mengatur pembingkaian foto.'))
            layout.addWidget(preview,alignment=Qt.AlignCenter); layout.addWidget(QLabel('Perbesar / perkecil')); layout.addWidget(zoom)
            def crop_image(size):
                w,h=source.size; side=max(20,int(min(w,h)/(zoom.value()/100)))
                left=max(0,(w-side)//2); top=max(0,(h-side)//2)
                return source.crop((left,top,left+side,top+side)).resize((size,size),Image.Resampling.LANCZOS)
            def update_preview():
                im=crop_image(300).convert('RGBA'); mask=Image.new('L',(300,300),0); ImageDraw.Draw(mask).ellipse((1,1,299,299),fill=255); im.putalpha(mask)
                tmp=os.path.join('storage','avatars','preview.png'); im.save(tmp); preview.setPixmap(QPixmap(tmp))
            zoom.valueChanged.connect(update_preview); update_preview()
            row=QHBoxLayout(); cancel=QPushButton('Batal'); save=QPushButton('Gunakan Foto'); save.setObjectName('Primary'); row.addWidget(cancel); row.addWidget(save); layout.addLayout(row); cancel.clicked.connect(dlg.reject)
            def save_photo():
                im=crop_image(512).convert('RGBA'); mask=Image.new('L',(512,512),0); ImageDraw.Draw(mask).ellipse((1,1,511,511),fill=255); im.putalpha(mask); im.save(self.avatar_path())
                query('UPDATE user_profiles SET avatar_path=:p WHERE user_id=:u',{'p':self.avatar_path(),'u':self.user['id']},fetch=False)
                self.load_avatar_preview(); self.update_header_avatar(); dlg.accept()
            save.clicked.connect(save_photo); dlg.exec()
        except Exception as e: QMessageBox.warning(self,'Foto Profil',f'Foto tidak dapat dibuka: {e}')

    def remove_avatar(self):
        path=self.avatar_path()
        if os.path.exists(path): os.remove(path)
        query('UPDATE user_profiles SET avatar_path=NULL WHERE user_id=:u',{'u':self.user['id']},fetch=False)
        self.load_avatar_preview(); self.update_header_avatar()

    def save_profile(self):
        try:
            v={k:x.text().strip() for k,x in self.profile_fields.items() if k!='bio'}; bio=self.profile_fields['bio'].toPlainText()
            query('UPDATE users SET full_name=:full_name,username=:username,email=:email WHERE id=:u',{'u':self.user['id'],**v},fetch=False)
            query('UPDATE user_profiles SET bio=:b WHERE user_id=:u',{'b':bio,'u':self.user['id']},fetch=False); QMessageBox.information(self,'Profil','Profil diperbarui.'); self.user.update(v)
        except Exception as e: QMessageBox.warning(self,'Profil',str(e))
    def change_password(self):
        from argon2 import PasswordHasher
        from argon2.exceptions import VerifyMismatchError
        d=QDialog(self); d.setWindowTitle('Ubah kata sandi'); f=QFormLayout(d)
        old=QLineEdit(); old.setEchoMode(QLineEdit.Password); new=QLineEdit(); new.setEchoMode(QLineEdit.Password); confirm=QLineEdit(); confirm.setEchoMode(QLineEdit.Password)
        f.addRow('Kata sandi saat ini',old); f.addRow('Kata sandi baru',new); f.addRow('Konfirmasi kata sandi',confirm)
        b=QPushButton('Perbarui kata sandi'); f.addRow(b)
        def save():
            try:
                row=query('SELECT password_hash FROM users WHERE id=:u',{'u':self.user['id']})[0]
                ph=PasswordHasher(); ph.verify(row['password_hash'],old.text())
                if len(new.text())<8: raise ValueError('Kata sandi baru minimal 8 karakter.')
                if new.text()!=confirm.text(): raise ValueError('Konfirmasi kata sandi tidak sama.')
                query('UPDATE users SET password_hash=:p WHERE id=:u',{'p':ph.hash(new.text()),'u':self.user['id']},fetch=False)
                QMessageBox.information(d,'Kata sandi','Kata sandi berhasil diperbarui.'); d.accept()
            except Exception as e: QMessageBox.warning(d,'Kata sandi',str(e))
        b.clicked.connect(save); d.exec()

    def refresh_admin(self):
        users=query('SELECT u.id,u.full_name,u.nim,u.username,u.email,r.name,u.is_active FROM users u JOIN roles r ON r.id=u.role_id ORDER BY u.id')
        t=self.admin_user; t.setColumnCount(7); t.setHorizontalHeaderLabels(['ID','Nama','NIM','Nama pengguna','Email','Peran','Aktif']); t.setRowCount(len(users))
        for i,r in enumerate(users):
            for j,v in enumerate(r.values()):t.setItem(i,j,QTableWidgetItem(str(v)))
        stats=query('SELECT (SELECT COUNT(*) FROM projects) projects,(SELECT COUNT(*) FROM tasks) tasks,(SELECT COUNT(*) FROM users) users')[0]
        self.admin_system.setColumnCount(2); self.admin_system.setHorizontalHeaderLabels(['Ukuran','Nilai']); self.admin_system.setRowCount(3)
        for i,(k,v) in enumerate(stats.items()):self.admin_system.setItem(i,0,QTableWidgetItem(k));self.admin_system.setItem(i,1,QTableWidgetItem(str(v)))
        logs=query('SELECT admin_id,action,target_type,target_id,created_at FROM admin_audit_logs ORDER BY created_at DESC LIMIT 100'); self.admin_audit.setColumnCount(5); self.admin_audit.setHorizontalHeaderLabels(['Admin','Tindakan','Sasaran','ID','Tanggal']); self.admin_audit.setRowCount(len(logs))
        for i,r in enumerate(logs):
            for j,v in enumerate(r.values()):self.admin_audit.setItem(i,j,QTableWidgetItem(str(v)))
    def change_user_role(self):
        t=self.admin_user; row=t.currentRow()
        if row<0:return
        uid=int(t.item(row,0).text())
        roles=QDialog(self); roles.setWindowTitle('Ubah Peran'); form=QFormLayout(roles); combo=QComboBox()
        combo.addItem('Administrator','Admin'); combo.addItem('Ketua Proyek','Project Leader'); combo.addItem('Anggota','Member')
        form.addRow('Peran baru',combo); btn=QPushButton('Simpan'); form.addRow(btn)
        def save_role():
            role=combo.currentData()
            query('UPDATE users SET role_id=(SELECT id FROM roles WHERE name=:r) WHERE id=:u',{'r':role,'u':uid},fetch=False)
            insert('INSERT INTO admin_audit_logs(admin_id,action,target_type,target_id) VALUES(:a,:x,\'user\',:t)',{'a':self.user['id'],'x':'Peran diubah menjadi '+combo.currentText(),'t':uid})
            roles.accept(); self.refresh_admin()
        btn.clicked.connect(save_role); roles.exec()
    def global_search(self):
        term,ok=QInputDialog.getText(self,'Pencarian Menyeluruh','Cari proyek, tugas, atau anggota:')
        if not ok or not term.strip():return
        like='%'+term.strip()+'%'; rows=query('SELECT name label,\'Project\' kind,id FROM projects WHERE name LIKE :q UNION ALL SELECT title,\'Task\',id FROM tasks WHERE title LIKE :q UNION ALL SELECT full_name,\'Member\',id FROM users WHERE full_name LIKE :q LIMIT 30',{'q':like})
        d=QDialog(self); d.setWindowTitle('Hasil pencarian'); l=QVBoxLayout(d); lst=QListWidget()
        for r in rows:lst.addItem(f"{r['kind']}  ·  {r['label']}  ·  #{r['id']}")
        l.addWidget(lst); d.resize(520,400); d.exec()
    def quick_create(self,name): self.open_page(name); self.add_record(name)
    def update_wallpapers(self):
        mode='dark' if self.theme=='dark' else 'light'
        base=os.path.join(os.path.dirname(os.path.dirname(__file__)),'assets','backgrounds')
        sidebar=os.path.join(base,f'sidebar_{mode}.png')
        dashboard=os.path.join(base,f'dashboard_{mode}.png')
        if hasattr(self,'sidebar_wall'):
            self.sidebar_wall.setPixmap(QPixmap(sidebar))
        if hasattr(self,'_main_backdrop'):
            self._main_backdrop.set_background(dashboard)
        nav_color='#24133F' if self.theme=='light' else '#FFFFFF'
        nav_hover='#8B35D7' if self.theme=='light' else '#F0ABFC'
        for label,btn in getattr(self,'nav_buttons',{}).items():
            if label=='Dashboard':
                btn.setStyleSheet(
                    "QPushButton#NavItem { background:qlineargradient(x1:0,y1:0,x2:1,y2:0,"
                    "stop:0 #A855F7,stop:1 #C084FC); color:white; border:1px solid #E9B8FF;"
                    "border-radius:13px; text-align:left; padding:7px 8px; font-weight:800; }"
                )
            else:
                btn.setStyleSheet(
                    f"QPushButton#NavItem {{ background:transparent; color:{nav_color}; border:0;"
                    "border-radius:13px; text-align:left; padding:7px 8px; font-weight:650; }"
                    f"QPushButton#NavItem:hover {{ background:transparent; color:{nav_hover}; border:0; }}"
                )

    def toggle_theme(self):
        self.theme='light' if self.theme=='dark' else 'dark'
        self.setStyleSheet(LIGHT if self.theme=='light' else DARK)
        self.update_wallpapers()
    def logout(self):
        timer=getattr(self,'chat_refresh_timer',None)
        if timer is not None: timer.stop()
        self.user=None; self.pages={}; self.show_login()
