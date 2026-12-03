from api.common.gms_dependency import *

class ReportEditHighlightTemp(object):
    """
    Steps of this template:
    1. Login GMS and open test page.
    2. Select test appliance.
    3. Select a record randomly and click edit icon.
    4. Verify the highlight record is correct in the new window.
    5. Close this window.
    author: bdong
    """
    #Overload the 'init' method to initialize variable
    def init(self):
        #Define the page api instance
        self.report = None
        self.key_header = []

        
    def addRecord(self):
        #Hook the 'add' method for adding new entry from appliance
        pass
        
    def deleteRecord(self):
        #Hook the 'delete' method for deleting new entry from appliance
        pass

    def before(self):
        #Hook the 'before' method for add additional operations before testing.
        pass
        
    def after(self):
        #Hook the 'after' method for adding additional operations after testing.
        pass
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sp = ApMgmGlobals.getAppliance()
        self.init()
        self.edit_name = 'Edit'
    
    def reportEditHighlightTemp(self):
        self.step.genStep('Login GMS and open page "{}".'.format(self.report.menu_nav[1]))
        assert_true(Login().login())
        menu = Menu()
        menu.open(self.report.menu_nav[0], self.report.menu_nav[1])

        self.before()

        self.addRecord()
        time.sleep(10)

        self.step.genStep('Select test appliance.')
        DynaTree().select("%s (%s)" % (self.sp['mgmt_addr'],self.sp['name'].upper()))
        time.sleep(6)

        self.step.genStep('Select a record randomly and click edit icon.')
        exp_dt = self.report.tb.data(columns=self.key_header)[1]
        if self._testMethodName == 'test_SaasoptimizationtabVerifyHighlight':
            self.report.be.icon(attr=self.report.be.el['common_element']['icon refresh_btn']).click()
        self.report.tb.select(2, self.edit_name, 5)

        self.step.genStep('Verify the highlight record is correct in the new window.')
        self.report.waitWaitingDialogInvisiable()
        active_xpath = '//div[@id="applianceSettingDialog"]//div[@class="grid-canvas"]/div[contains(@class,"active")]'
        #section = self.report.be.icon(attr=self.report.be.el['common_element']['icon edit_dialog']).xpath
        #canvas_loc = self.report.be.icon(attr=self.report.be.el['common_element']['icon grid_canvas'],
        #                              section=section).loc
        #real_dt = canvas_loc.find_element_by_xpath('.//div[contains(@class,"active")]').text.split('\n')
        real_dt = self.report.tb.ui.getLocatorBy('xpath',active_xpath).text.split('\n')
        for dt in exp_dt:
            assert_true(dt in real_dt)

        self.step.genStep('Close this window.')
        self.report.be.icon(attr=self.report.be.el['common_element']['icon x_close'], ignore_hidden=True).click()

        self.after()
        
    def tearDown(self):
        try:
            self.deleteRecord()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
