from api.common.gms_dependency import *

class TGTableSearchTemp(object):
    """
    Steps of this template:
    1. Send a keyword into inputbox 'Search' and verify entries can be filterd correctly.
    2. Send a random string into inputbox 'Search' and verify entries can be filterd correctly.
    3. Clear inputbox 'Search' and verify the table is restored.
    
    author: bdong
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        #Define the page api instance
        self.temp = None
        self.tgel = None
    
    def before(self):
        #Hook the 'before' method for adding additional operations before testing.
        pass
    
    def after(self):
        #Hook the 'after' method for adding additional operations after testing.
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.tables = None
        self.search_columns = []
        assert_true(Login().login())
        self.tg = TemplateGroups()
        self.init()
        self.menu = Menu()
        self.menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.step.genStep("Select a template")
        self.panel = self.tg.be.icon(attr=self.tg.el['icon temp_control_panel']).xpath
        self.tg.switchTemplate(self.temp)
        if self.tables is None: self.tables = [self.tg.tb]
        if self.search_columns == []:
            self.search_columns = [x.index for x in self.tables]
        
    def tgTableSearchTemp(self):
        self.before()
        
        for n,tb in enumerate(self.tables):
            orig_table = tb.data()
            columns = list(map(list, list(zip(*orig_table))))[tb.header.index(self.search_columns[n])]
            search_keys = [random.choice([x for x in columns if x])]
            search_keys.extend([genRandomChar('alphabet', 10),'\ue007'])
            for key in search_keys:
                self.step.genStep('Input key "%s".' % key)
                self.tg.be.inputbox(ui_name=self.tgel['inputbox search'], section=tb.table, ignore_hidden=True).set(key)
                self.step.genStep('Verify entries can be filterd correctly.')
                exp_table = orig_table if key == '\ue007' else [x for x in orig_table if any(isinstance(y, str) and key in y for y in x)]
                cur_table = tb.data()
                self.step.genInfo('Cur data: %s, exp data: %s.' % (cur_table, exp_table))
                assert_true(assertRecordsEqual(cur_table, exp_table))
                
        self.after()
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
