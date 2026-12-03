from api.appliancemanager.appliancemgmt import ApplianceMgmt

class AdminHTTPSCertificate(ApplianceMgmt):
    def __init__(self):
        super(AdminHTTPSCertificate, self).__init__(["Administration", "HTTPS Certificate"])
        self.el = self.be.el['vxoa_admin_https_certificate']
    
    def addCustomCert(self, certs, passphrase=''):
        path = 'resources/certs/httpscerts/'
        self.be.radiobutton(ui_name=self.el['radiobutton def_custom']).set(True)
        self.be.button(ui_name=self.el['button def_upload']).click()
        if certs[0]: self.be.uploadfile(ui_name=self.el['uploadfile add_dlg_inter_cert']).set(path+certs[0]+'.pem')
        if certs[1]: self.be.uploadfile(ui_name=self.el['uploadfile add_dlg_cert']).set(path+certs[1]+'.crt')
        if certs[2]: self.be.uploadfile(ui_name=self.el['uploadfile add_dlg_private_key']).set(path+certs[2]+'.key')
        self.be.inputbox(ui_name=self.el['inputbox add_dlg_passphrase']).set(passphrase)
        
