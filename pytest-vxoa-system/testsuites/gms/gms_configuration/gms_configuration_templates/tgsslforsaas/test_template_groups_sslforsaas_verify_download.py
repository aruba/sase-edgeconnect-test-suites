import pytest
from api.common.gms_dependency import *
import os, glob
from OpenSSL import crypto

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsslforsaas,
    pytest.mark.test_template_groups_sslforsaas_verify_download
]
class TestTemplateGroupsSslforsaasverifydownload(unittest.TestCase):
    """
    Verify the SSL for SaaS template-download button in New template group
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tg =  TemplateGroups()
        self.els = dict(list(self.tg.be.el["gms_templates"].items()) + list(self.tg.be.el["gms_templates_sslforsaas"].items()))
        self.path = self.drive_data['path'][0]
        self.certs = random.choice(self.drive_data['cert_files'])
        Menu().open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        
    def __download(self, key, encrypt = True):
        self.__rmCertFiles()
        
        self.step.genStep("download the key and cert step by step")
        self.tg.be.button(ui_name=self.els["button download_cert"], ignore_hidden=True).click(1)
        self.tg.be.checkbox(ui_name = self.els['checkbox download_key'],section =self.els['section cert_info']).set(key)
        
        if key:
            if encrypt:
                self.tg.be.radiobutton(ui_name = self.els['radiobutton encrypt_yes'],
                                       ignore_hidden = True, axes="preceding-sibling").set(True)
                self.step.genStep('Verify the OK button is disabled when Encrypt is Yes but passphrase is empty')
                assert_false(self.tg.be.button(ui_name = self.els['button ok'],
                                               section = self.els['section cert_info']).is_enabled())
                self.tg.be.inputbox(ui_name = self.els['inputbox passphrase'],
                                    section = self.els['section cert_info']).set(self.drive_data['passphrase'][0])
            else:
                self.tg.be.radiobutton(ui_name = self.els['radiobutton encrypt_no'],
                                       ignore_hidden = True, axes="preceding-sibling").set(True)
                self.step.genStep('Verify Passphrase is disabled')
                assert_false(self.tg.be.inputbox(ui_name = self.els['inputbox passphrase'],
                                                 section = self.els['section cert_info']).is_enabled())
        else:
            self.step.genStep('Verify encrypt options, passphrase are disabled')
            assert_false(self.tg.be.radiobutton(ui_name = self.els['radiobutton encrypt_yes'],
                                                ignore_hidden = True, axes="preceding-sibling").is_enabled())
            assert_false(self.tg.be.radiobutton(ui_name = self.els['radiobutton encrypt_no'],
                                                ignore_hidden = True, axes="preceding-sibling").is_enabled())
            assert_false(self.tg.be.inputbox(ui_name = self.els['inputbox passphrase'],
                                             section = self.els['section cert_info']).is_enabled())
        self.tg.be.button(ui_name = self.els['button ok'], section = self.els['section cert_info']).click()
        self.tg.be.inputbox(ui_name = self.els['inputbox filename'], ignore_hidden = True,
                            section = self.els['section save_cert']).set(self.drive_data['downloaded_builtin_cert_filename'][0] + '.cer')
        self.tg.be.button(ui_name = self.els['button save'], section = self.els['section save_cert']).click(1)
    
        assert_true(waitDownloadFinished(os.environ['HOME'] + '/Downloads/' + self.drive_data['downloaded_builtin_cert_filename'][0] + '.cer'))
                                         
        if key:
            self.tg.be.inputbox(ui_name = self.els['inputbox filename'], ignore_hidden = True,
                                section = self.els['section save_key']).set(self.drive_data['downloaded_builtin_cert_filename'][0] + '.key')
            self.tg.be.button(ui_name = self.els['button save'], section = self.els['section save_key']).click(2)
            assert_true(waitDownloadFinished(os.environ['HOME'] + '/Downloads/' +
                                             self.drive_data['downloaded_builtin_cert_filename'][0] + '.key'))

        self.step.genStep('Verify the cert file with openssl and REST API')
        assert_equal(self.__getCertSN(self.path + self.certs +'.pem'),
                     self.__getCertSN(os.environ['HOME'] + '/Downloads/' + self.drive_data['downloaded_builtin_cert_filename'][0] + '.cer'))
                     
    def __rmCertFiles(self):
        self.step.genStep('Clear cert and key files')
        files = glob.glob(os.environ['HOME'] + '/Downloads/' +
                          self.drive_data['downloaded_builtin_cert_filename'][0] + '*.*')
        for f in files:
            os.remove(f)

    def __getCertSN(self, certfile):
        cert = crypto.load_certificate(crypto.FILETYPE_PEM, file(certfile).read())
        return cert.get_serial_number()


    def test_TemplateGroupSslforsaasverifydownload(self):
        self.step.genStep("Switch to Default Template Group and select SSL for SaaS template")

        self.step.genStep("create a new template group")
        self.groupname = genRandomChar('alphabet', 8)
        self.step.genStep("Create a new template group %s" % self.groupname)
        self.tg.addTempGroup(self.groupname)
        self.tg.switchTemplate(self.els["link tn_sslforsaas"])

        self.step.genStep("choose custom ca certificate and choose decrypt-use ca certificate")
        self.tg.be.radiobutton(ui_name=self.els["radiobutton decrypt_ca"], ignore_hidden=True, axes='preceding-sibling').set()
        self.tg.be.button(ui_name=self.els["button approve"], ignore_hidden=True,section=self.els['section ssl_decypt']).click(3)
        self.tg.be.radiobutton(ui_name=self.els["radiobutton custom_ca"], ignore_hidden=True, axes='preceding-sibling').set(True)

        self.step.genStep("upload a pem and key")
        self.tg.be.button(ui_name=self.els["button add_cert"], ignore_hidden=True).click(1)
        self.tg.be.uploadfile(ui_name=self.els['uploadfile cert'], section=self.els['section add_cert']).set(self.path + self.certs + '.pem')
        self.tg.be.uploadfile(ui_name=self.els['uploadfile key'], section=self.els['section add_cert']).set(self.path + self.certs + '.key')
        if 'none' not in self.certs:
            self.tg.be.inputbox(ui_name=self.els['inputbox passphrase'], section=self.els['section add_cert']).set(self.drive_data['passphrase'][0])
        self.tg.be.button(ui_name=self.els['button dialog_add'], section=self.els['section add_cert']).click(1)
        self.tg.waitWaitingDialogInvisiable()
        
        self.tg.be.button(ui_name=self.els['button save'],section=self.tg.be.icon(attr=self.els['icon temp_control_panel'],comment='Template control panel').xpath).click(1)
        self.tg.waitWaitingDialogInvisiable()

        self.step.genStep('Download CA cert with encrypt key')
        self.__download(True, True)

        self.step.genStep('Download CA cert with key non-encrypted')
        self.__download(True, False)

        self.step.genStep('Download CA cert without key')
        self.__download(False, False)
        
    def tearDown(self):
        try:
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
