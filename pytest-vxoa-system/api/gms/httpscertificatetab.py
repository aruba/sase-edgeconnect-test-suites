from .report import TabReport
from api.common.appliancerestsession import RestURL
import re

class HTTPSCertificateTab(TabReport):
    """
    Load HTTPS Certificate tab from UI
    """
    def __init__(self):
        super(HTTPSCertificateTab, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link administration'],self.be.el['gms_main_menu']['link tabs_https_certificate']]
        self.el = self.be.el['gms_admin_https_certificate']
        self.tb(index=self.el['table appliance_name'])
        self.rest = RestURL.HTTPSCERTIFICATE_CONFIG
    
    def parseRest(self, rest_dict):
        if "use_custom_cert" in rest_dict:
            return [["Self Signed", "Ecorg", "", "", ""]]
        else:
            return [["Custom", rest_dict["results"][2]["issuer"], rest_dict["results"][3]["subject"], "View", " ".join(re.split(r'\s+', rest_dict["results"][5]["valid_to"]))]]
    
    def addCustomCert(self, certs, passphrase=''):
        path = 'resources/certs/httpscerts/'
        vel = self.be.el['vxoa_admin_https_certificate']
        self.be.radiobutton(ui_name=vel['radiobutton def_custom']).set(True)
        self.be.button(ui_name=vel['button def_upload']).click()
        if certs[0]: self.be.uploadfile(ui_name=vel['uploadfile add_dlg_inter_cert'], ignore_hidden=True).set(path+certs[0]+'.pem')
        if certs[1]: self.be.uploadfile(ui_name=vel['uploadfile add_dlg_cert'], ignore_hidden=True).set(path+certs[1]+'.crt')
        if certs[2]: self.be.uploadfile(ui_name=vel['uploadfile add_dlg_private_key'], ignore_hidden=True).set(path+certs[2]+'.key')
        self.be.inputbox(ui_name=vel['inputbox add_dlg_passphrase'], ignore_hidden=True).set(passphrase)
        
