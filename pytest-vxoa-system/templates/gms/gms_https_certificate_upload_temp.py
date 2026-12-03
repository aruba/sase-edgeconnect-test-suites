from api.common.gms_dependency import *

class GmsHTTPSCertificateUploadTemp(object):
    """
    Steps of this template:
    1. Login GMS
    2. Open dialog via Orchestrator -> HTTPS Certificate
    3. Select certificate for Intermediate Certificate File
    4. Select certificate for Certificate File
    5. Select certificate for Private Key File
    6. Click on button "Upload"
    7. Verify waiting dialog with text "Restarting Orchestrator - the application will be unreachable for a couple of minutes" is displayed.
    8. Wait for one minute and refresh the web page
    9. Verify the login page is displayed
    10. Re-login GMS and open the dialog
    11. Verify "Issuer" is changed to the cert selected in step #3
    12. Verify "Issued to" is changed to the cert selected in step #4
    13. Verify gms is actually using the new certificates by running command "openssl s_client -connect <GMS_IP>:443" in selenium server session
    
    author: yizhang
    """
    #Overload the 'init' method to initialize variable
    def init(self):
        self.intercert = None
        self.certfile = None
        self.keyfile = None
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.report = Httpscertificate()
        assert_true(Login().login())
        self.menu = Menu()
        self.menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        self.intercerts = self.drive_data['intercerts']
        self.certfiles = self.drive_data['valid_certfiles']
        self.keyfiles = self.drive_data['keyfiles']
        self.path = self.drive_data['path'][0]
        self.sel_session = session.Traffic_Generator(GmsTestGlobals.getSelServer())
        self.init()
        
    def gmsHTTPSCertificateUploadTemp(self, user=None):
        #self.step.genStep("Select '%s.pem' for '%s'." % (self.intercert, self.report.el['uploadfile def_inter_cert']))
        #self.report.be.uploadfile(ui_name=self.report.el['uploadfile def_inter_cert']).set(self.path + self.intercert + ".pem")
        self.step.genStep("Select '%s.crt' for '%s'." % (self.certfile, self.report.el['uploadfile def_certfile']))
        self.report.be.uploadfile(ui_name=self.report.el['uploadfile def_certfile']).set(self.path + self.certfile + ".crt")
        self.step.genStep("Select '%s.key' for '%s'." % (self.keyfile, self.report.el['uploadfile def_keyfile']))
        self.report.be.uploadfile(ui_name=self.report.el['uploadfile def_keyfile']).set(self.path + self.keyfile + ".key")
        
        self.step.genStep("Click on button '%s'." % self.report.el['button def_upload'])
        self.report.be.button(ui_name=self.report.el['button def_upload']).click()
        
        self.step.genStep("Verify waiting dialog with text '%s' is displayed." % self.report.el['text restart_orch'])
        self.report.be.wait(15).until(self.report.be.ec.text_to_be_present_in_element(self.report.be.icon(attr=self.report.be.el['common_element']['icon wait_dialog']).xpath, self.report.el['text restart_orch']))
        
        self.step.genStep("Wait for 30 seconds.")
        time.sleep(30)
        
        self.step.genStep("Re-login GMS and open the dialog.")
        assert_true(Login().login(user,user))
        self.report = Httpscertificate()
        self.menu = Menu()
        self.menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        
        self.step.genStep("Verify '%s' is changed to '%s'." % (self.report.el['text def_issuer'], self.intercert))
        assert_true(self.report.be.text(ui_name=self.intercert).is_displayed())
        
        self.step.genStep("Verify '%s' is changed to '%s'." % (self.report.el['text def_issued_to'], self.certfile))
        assert_true(self.report.be.text(ui_name=self.certfile).is_displayed())
        
        self.step.genStep("Click on button Cancel to close the dialog.")
        self.report.be.button(ui_name=self.report.el['button def_cancel'], section=self.report.be.icon(attr=self.report.el['icon whole']).xpath).click(1)
        
        self.step.genStep("Verify gms is actually using the new certificates.")
        response = self.sel_session.execute("openssl s_client -connect %s:443" % GmsTestGlobals.getGMSHost()['mgmt_addr'])
        self.step.genInfo(response)
        assert_true(self.intercert in response)
        assert_true(self.certfile in response)
        
    def tearDown(self):
        try:
            self.sel_session.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
