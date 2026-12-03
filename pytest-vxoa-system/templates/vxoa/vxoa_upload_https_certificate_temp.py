from api.common.apmgm_dependency import *

class VxoaUploadHTTPSCertificateTemp(object):
    """
    Steps of this template:
    1. Select radiobutton Custom Certificate
    2. Click enabled button Upload and Replace
    3. Upload Intermediate Certificate File, Certificate File and Private Key File
    4. Verify button Add is enabled and click on it
    5. Verify dialog is closed
    6. Click on button Apply to save the changes
    7. Refresh the page
    8. Verify labels "Issuer", "Issued to" are updated
    9. Verify certificates are uploaded via checking REST data
    10. Select radiobutton Self Signed Certificate
    11. Click on button Apply to save the changes
    12. Refresh the page
    13. Verify labels "Issuer", "Issued to" are restored to blank
    14. Verify certificates are restored to default via checking REST data
    
    author: yizhang
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        self.certs = []

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.page = AdminHTTPSCertificate()
        self.passphrase = ''
        self.sel = Sel()
        self.init()
    
    def verify(self):
        pass
    
    def vxoaUploadHTTPSCertificateTemp(self):
        self.step.genStep("Add custom certificate: %s." % self.certs)
        self.page.addCustomCert(self.certs, self.passphrase)
        
        self.step.genStep("Verify button Add is enabled and click on it.")
        btn_add = self.page.be.button(ui_name=self.page.el['button add_dlg_add'])
        assert_true(btn_add.is_enabled())
        btn_add.click()
        self.page.waitWaitingDialogInvisiable()
        
        self.step.genStep("Verify dialog is closed.")
        add_dlg = self.page.be.icon(attr=self.page.el['icon add_section'])
        assert_false(add_dlg.is_displayed())
        
        self.step.genStep("Click on button Apply.")
        self.page.be.button(ui_name=self.page.el['button apply']).click(10)
        
        self.step.genStep("Re-login.")
        self.sel.driver.delete_all_cookies()
        assert_true(Login().login())
        self.page = AdminHTTPSCertificate()
        
        self.step.genStep("Verify current page is %s." % self.page.el['text title'])
        assert_true(self.page.el['text title'] in self.page.be.icon(attr=self.page.el['icon help_section']).text)
        
        self.step.genStep("Verify 'Issuer', 'Issued to' are updated.")
        assert_equal(self.page.be.icon(attr=self.page.el['icon issuer'],num=2).text, self.certs[0])
        assert_equal(self.page.be.icon(attr=self.page.el['icon issued_to'],num=2).text, self.certs[1])
        
        self.verify()
        
        self.step.genStep("Verify certificates are uploaded via checking REST data.")
        rest = applianceGet(RestURL.HTTPSCERTIFICATE_CONFIG)
        self.step.genInfo(rest)
        assert_true('results' in rest and rest['results'][2]['issuer'] == self.certs[0] and rest['results'][3]['subject'] == self.certs[1])
        
        self.step.genStep("Select '%s' and click on button Apply." % self.page.el['radiobutton def_self'])
        self.page.be.radiobutton(ui_name=self.page.el['radiobutton def_self']).set(True)
        self.page.be.button(ui_name=self.page.el['button apply']).click(10)
        
        self.step.genStep("Re-login the page.")
        self.sel.driver.delete_all_cookies()
        assert_true(Login().login())
        self.page = AdminHTTPSCertificate()
        
        self.step.genStep("Verify 'Issuer', 'Issued to' are restored to blank.")
        assert_equal(self.page.be.icon(attr=self.page.el['icon issuer'],num=2).text, '')
        assert_equal(self.page.be.icon(attr=self.page.el['icon issued_to'],num=2).text, '')
        
        self.step.genStep("Verify certificates are restored to default via checking REST data.")
        rest = applianceGet(RestURL.HTTPSCERTIFICATE_CONFIG)
        self.step.genInfo(rest)
        assert_true('use_custom_cert' in rest and not rest['use_custom_cert'])
        
    def tearDown(self):
        try:
            appliancePost(RestURL.HTTPSCERTIFICATE_CONFIG, {})
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
