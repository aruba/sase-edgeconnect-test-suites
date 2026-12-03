from api.common.gms_dependency import *

class TgHTTPSCertificateUploadTemp(object):
    """
    Steps of this template:
    1. Login GMS
    2. Open Configuration -> Templates tab
    3. Clean up templates and select default template group
    4. Select appliance A from the tree
    5. Upload customized certificate and private key
    6. Save the changes and apply the template to appliance A
    7. Verify content for "Issuer", "Issued to" are updated with correct data
    8. Verify template is applied to appliance A via checking REST data
    9. Restore to self signed certificate
    10. Save the chagnes and apply the template to appliance A
    11. Verify content for "Issuer", "Issued to" are restored to blank
    12. Verify template is applied to appliance A via checking REST data
    
    author: yizhang
    """
    #Overload the 'init' method to initialize variable
    def init(self):
        self.certs = []
    
    def verify(self):
        pass
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tg = TemplateGroups()
        self.el = self.tg.be.el['gms_templates_https_certificate']
        self.menu = Menu()
        self.menu.open(self.tg.menu_nav[0], self.tg.menu_nav[1])
        self.step.genStep("Clean up templates and select default template group")
        self.tg.delTempGroup()
        self.tg.deselectAllTemplates()
        self.temp = self.tg.el['link tn_https_certificate']
        self.panel = self.tg.be.icon(attr=self.tg.el['icon temp_control_panel']).xpath
        self.save_btn = self.tg.be.button(ui_name=self.tg.el['button save'], section=self.panel)
        self.saveas_btn = self.tg.be.button(ui_name=self.tg.el['button saveas'], section=self.panel)
        self.cancel_btn = self.tg.be.button(ui_name=self.tg.el['button cancel'], section=self.panel)
        self.apply_btn = self.tg.be.button(ui_name=self.tg.el['button apply_templates'], section=self.panel)
        self.save_btn.click(1)
        self.tg.waitWaitingDialogInvisiable()
        self.groupname = genRandomChar('alphabet', 8)
        self.step.genStep("Create a new template group %s" % self.groupname)
        self.tg.addTempGroup(self.groupname)
        self.spa = ApMgmGlobals.getAppliance()
        self.step.genStep("Select appliance A from the tree.")
        self.sp_name = "%s (%s)" % (self.spa['mgmt_addr'], self.spa['name'].upper())
        self.tree = DynaTree()
        self.tree.select(self.sp_name)
        self.step.genStep("Switch to template %s." % self.temp)
        self.tg.switchTemplate(self.temp)
        self.passphrase = ''
        self.init()
        
    def tgHTTPSCertificateUploadTemp(self):
        self.step.genStep("Upload certificates: %s, passphrase: %s." % (self.certs, self.passphrase))
        self.tg.uploadHTTPSCertificate(self.certs, self.passphrase)
        
        self.step.genStep("Verify button Add is enabled and click on it.")
        btn_add = self.tg.be.button(ui_name=self.el['button add_dlg_add'])
        assert_true(btn_add.is_enabled())
        btn_add.click()
        self.tg.waitWaitingDialogInvisiable()
        
        self.step.genStep("Verify dialog is closed.")
        add_dlg = self.tg.be.icon(attr=self.el['icon add_section'])
        assert_false(add_dlg.is_displayed())
        
        self.step.genStep("Apply the template to appliance A.")
        status = self.tg.applyTemp([self.temp])
        assert_equal(status[self.spa['name'].upper()][self.temp], 'Set successful.')
        
        self.step.genStep("Verify 'Issuer', 'Issued to' are updated.")
        assert_equal(self.tg.be.icon(attr=self.el['icon issuer'],num=2).text, self.certs[0])
        assert_equal(self.tg.be.icon(attr=self.el['icon issued_to'],num=2).text, self.certs[1])
        
        self.step.genStep("Verify changes are applied to appliance A via checking rest data.")
        self.rest = applianceGet(RestURL.HTTPSCERTIFICATE_CONFIG)
        self.step.genInfo(self.rest)
        assert_true('results' in self.rest and self.rest['results'][2]['issuer'] == self.certs[0] and self.rest['results'][3]['subject'] == self.certs[1])
        
        self.verify()
        
        self.step.genStep("Select '%s'." % self.el['radiobutton def_self'])
        self.tg.be.radiobutton(ui_name=self.el['radiobutton def_self']).set(True)
        
        self.step.genStep("Apply the template to appliance A.")
        status = self.tg.applyTemp([self.temp])
        assert_equal(status[self.spa['name'].upper()][self.temp], 'Set successful.')
        
        self.step.genStep("Verify 'Issuer', 'Issued to' are restored to blank.")
        assert_equal(self.tg.be.icon(attr=self.el['icon issuer'],num=2).text, '')
        assert_equal(self.tg.be.icon(attr=self.el['icon issued_to'],num=2).text, '')
        
        self.step.genStep("Verify certificates are restored to default via checking REST data.")
        self.rest = applianceGet(RestURL.HTTPSCERTIFICATE_CONFIG)
        self.step.genInfo(self.rest)
        assert_true('use_custom_cert' in self.rest and not self.rest['use_custom_cert'])
        
    def tearDown(self):
        try:
            self.tg.delTempGroup()
            if 'results' in self.rest:
                self.tg.applyTemp([self.temp])
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
