from api.common.gms_dependency import *

class GmsEditApplyTemp(object):
    """
    Steps of this template:
    1. Click on Edit link in report.
    2. Verify edit dialog is opened.
    3. Configure settings in Edit dialog.
    4. Click on button Apply.
    5. Verify the rest data equals to the UI data.
    6. Verify the configure data equals to the UI data.
    author: llei
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        #Define the page api instance
        self.report = None
        self.report.vel = None
        self.conf_settings = None

    def before(self):
        #Hook the 'before' method for adding additional operations before testing.
        pass

    def extra(self):
        #Hook the 'extra' method for adding extra operations.
        pass

    def after(self):
        #Hook the 'after' method for adding additional operations after testing.
        pass
    
    def config(self):
        #Hook the 'config' method for configuring settings in Edit dialog.
        pass

    def verify(self):
        self.step.genStep("Verify the table data is correct")
        rest1 = applianceGet(self.report.rest, other_app='no')
        self.app1 = ApMgmGlobals.getAppliance()
        rest_config = [[self.app1['name'].upper(),rest1]]
        self.ap_rst = self.report.parseNeConfig(rest_config)
        self.ui_rep = self.report.tb.data(columns=self.columns,included=False)
        #self.ui_rep = self.report.tb.data(columns=self.report.be.dict_filter(self.report.el,'table edit').values(), included=False)
        self.step.genInfo('GMS UI report data: %s, Rest data: %s.' % (self.ui_rep, self.ap_rst))
        assert_true(assertRecordsEqual(self.ui_rep, self.ap_rst))

    def restore(self):
        #Hook the 'restore' method for adding additional operations after testing.
        pass

    def rebootAppliance(self):
        #Hook the 'restore' method for rebooting appliance
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.app = ApMgmGlobals.getAppliance()
        self.tree = DynaTree()
        self.ip_name = self.tree.getAppIPName()[0]
        self.app_name = self.app['name'].upper()
        self.menu = Menu()
        self.init()
        self.columns=list(self.report.be.dict_filter(self.report.el,'table edit').values())
        self.common_el = self.report.be.el['common_element']
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])

    def gmsEditApplyTemp(self):
        self.before()
        self.tree.select("%s (%s)" % (self.app['mgmt_addr'], self.app_name))
        self.step.genStep("Click Edit icon.")
        self.report.tb.select(row=1, column=self.report.el['table edit'], click=10)
        self.edit_sec = self.report.be.icon(attr=self.common_el['icon edit_dialog'], attr_partial=False)
        self.edit_section = self.edit_sec.xpath
        self.extra()
        button_set = self.report.be.icon(attr=self.common_el['icon btn_set'], section=self.edit_section).xpath
        self.apply_btn = self.report.be.button(ui_name=self.common_el['button apply'], section=button_set)
        # self.cancel_btn = self.report.be.button(ui_name=self.common_el['button cancel'], section=button_set)

        self.step.genStep("Verify the Edit dialog is displayed.")
        assert_true(self.edit_sec.is_displayed())

        self.step.genStep("Configure settings in Edit dialog.")
        self.config()
        self.step.genStep("Click on button apply.")
        self.apply_btn.click(1)
        self.rebootAppliance()
        self.report.waitWaitingDialogInvisiable()
        time.sleep(3)

        self.step.genStep("Verify the rest data equals to the UI data.")
        self.verify()

        self.step.genStep("Verify the configure data equals to the UI data.")
        assert_true(self.conf_settings in self.ui_rep)

        self.after()
        
    def tearDown(self):
        try:
            self.restore()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
