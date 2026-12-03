from api.common.apmgm_dependency import *

class VxoaTableSearchTemp(object):
    """
    Steps of this template:
    1. Send a keyword into inputbox 'Search' and verify entries can be filterd correctly.
    2. Send a random string into inputbox 'Search' and verify entries can be filterd correctly.
    3. Clear inputbox 'Search' and verify the table is restored.
    
    *4. You can overload 'before' and 'after' method to add more testing steps.
    
    author: rwei
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        #Define the page api instance
        self.page = None
        
        #Define tables if there are multiple tables
        #self.tables = [self.page.tb1, self.page.tb2]
        
        #Define search columns for tables. Use index column if they are not defined.
        #self.search_columns = [self.page.el['table tb1_header'], self.page.el['table tb2_header']]
        
    def before(self):
        #Hook the 'before' method for adding additional operations before testing.
        pass
    
    def after(self):
        #Hook the 'after' method for adding additional operations after testing.
        pass
    
    def restore(self):
        #Hook the 'restore' method for restoring configuration.
        pass
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tables = None
        self.search_columns = []
        self.init()
        if self.tables is None: self.tables = [self.page.tb]
        if self.search_columns == []:
            self.search_columns = [x.index for x in self.tables]
        
    def vxoaTableSearchTemp(self):
        self.before()
        
        for n,tb in enumerate(self.tables):
            orig_table = tb.data()
            columns = list(map(list, list(zip(*orig_table))))[tb.header.index(self.search_columns[n])]
            search_keys = [random.choice([x for x in columns if x])]
            search_keys.extend([genRandomChar('alphabet', 10),'\ue007'])
            for key in search_keys:
                self.step.genStep('Input key "%s".' % key)
                self.page.be.inputbox(ui_name=self.page.el['inputbox def_search'], section=tb.table, ignore_hidden=True).set(key)
                self.step.genStep('Verify entries can be filterd correctly.')
                exp_table = orig_table if key == '\ue007' else [x for x in orig_table if any(isinstance(y, str) and key in y for y in x)]
                cur_table = tb.data()
                self.step.genInfo('Cur data: %s, exp data: %s.' % (cur_table, exp_table))
                assert_true(assertRecordsEqual(cur_table, exp_table))
        self.after()
        
    def tearDown(self):
        try:
            self.restore()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
