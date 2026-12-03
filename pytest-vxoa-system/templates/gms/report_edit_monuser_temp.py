from api.common.gms_dependency import *

class ReportEditMonUserTemp(object):
    """
    steps of this template:
    1.log into system with monuser,monuser
    2.check the "edit table column" is not displayed.
    
    """
    def init(self):
        #Define the page api instance
        self.report = None
    
    def before(self):
        #Hook the 'before' method for adding additional operations before testing.
        pass
        
    def after(self):
        #Hook the 'after' method for adding additional operations after testing.
        pass
        
    def verifyTable(self):
        self.step.genStep("Verify table 'edit' is not displayed.")
        act_hdr = self.report.tb.header
        assert_false('Edit' in act_hdr)

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.tree = DynaTree()
        self.menu = Menu()
        self.init()
        self.init_el = self.report.be.el['initialization']
        assert_true(Login().login(self.init_el['text mon_user'],self.init_el['text mon_user']))
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
    def reportEditMonUserTemp(self):
        self.before()
        if self.report.be.dict_filter(self.report.el,'table '):
            self.verifyTable()
        self.after()

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
