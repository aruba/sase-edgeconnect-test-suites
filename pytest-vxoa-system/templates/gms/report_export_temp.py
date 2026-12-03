from api.common.gms_dependency import *
from datetime import datetime,timedelta
import csv,io

class ReportExportTemp(object):
    """
    Steps of this template:
    1. Open templates tab and apply a user-defined template to all appliances.
    2. Open the report tab and click 'Export' button
    3. Verify the downloaded cvs file
    
    author: rwei
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        #Define the page api instance
        self.report = None
        #Define the name of the downloaded file (e.g. 'dateTimeReport-%m-%d-%Y.csv')
        self.file_name = None
        
    def before(self):
        #Hook the 'before' method for adding additional operations before testing.
        pass
        
    def after(self):
        #Hook the 'after' method for adding additional operations after testing.
        pass
        
    def config(self):
        #Hook the 'config' method for adding configuration for template.
        pass
        
    def parseTable(self):
        if self.columns[1]:
            self.exp_header = [x for x in self.report.tb.header if x in self.columns[0]]
        else:
            self.exp_header = [x for x in self.report.tb.header if x not in self.columns[0]]
        self.exp_data = self.report.tb.data(columns=self.exp_header)
        
        header = self.content[3]
        self.act_header = [x for x in header if x in self.exp_header]
        header_index = [header.index(x) for x in self.act_header]
        self.act_data = [[' '.join(y[x].split()) for x in header_index] for y in self.content[4:]]
        
    def verifyTable(self):
        self.step.genInfo('Exp header: %s, Act header: %s.' % (self.exp_header, self.act_header))
        assert_equal(self.exp_header, self.act_header)
        for data in self.exp_data:
            while True:
                if 'Yes' in data: data[data.index('Yes')] = 'true'
                elif 'No' in data: data[data.index('No')] = 'false'
                elif 'up - active' in data: data[data.index('up - active')] = 'Up - Active'
                else: break
        self.exp_data = [[' '.join(x.split()) for x in y] for y in self.exp_data]
        self.step.genInfo('Exp data: %s, Act data: %s.' % (self.exp_data, self.act_data))
        assert_true(assertRecordsEqual(self.exp_data, self.act_data))
        
    def verifyTitleTime(self):
        self.act_title = self.content[0][0]
        self.step.genInfo('Exp title: %s, Act title: %s.' % (self.exp_title, self.act_title))
        assert_equal(self.exp_title, self.act_title)
        time_str = self.content[1][0].split()
        self.act_time = datetime.strptime("%s %s %s %s %s" % (time_str[2], time_str[3][0:-2], time_str[4], time_str[5], time_str[6]), '%b %d %Y %I:%M:%S %p')
        self.step.genInfo('Exp time: %s, Act time: %s.' % (self.exp_time, self.act_time))
        assert_true(self.exp_time - self.act_time < timedelta(seconds=25))
        
    def restore(self):
        #Hook the 'restore' method for adding additional restore settings.
        self.tg.switchTempGroup(self.tg.el['default_temp_group'])
        self.tg.deselectAllTemplates()
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.menu = menu = Menu()
        self.tg = TemplateGroups()
        self.ls_downloads = 'ls ~/Downloads/*.csv'
        self.rm_downloads = 'rm -rf ~/Downloads/*.csv'
        self.cat_downloads = 'cat ~/Downloads/*.csv'
        self.query_time = 'date +"%F %T"'
        self.time_fmt = '%Y-%m-%d %H:%M:%S'
        self.file_title = None
        self.columns = None
        self.init()
        self.columns = self.columns if self.columns else ([self.report.el['table edit']], False)
        self.exp_title = self.file_title if self.file_title else "%s Report" % self.report.menu_nav[1]
        time.sleep(5)
        menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.sel_session = session.Traffic_Generator(GmsTestGlobals.getSelServer())
        
    def reportExportTemp(self, config_req=False):
        self.before()
        self.config_req = config_req
        self.step.genStep("Select all appliances")
        tree = DynaTree()
        tree.select(tree.el['link tree_root'])
        
        if self.config_req:
            
            self.step.genStep("Click '%s' link." % self.report.el['text def_link_template'])
            self.report.be.text(ui_name=self.report.el['text def_link_template']).click(10)
            
            self.groupname = genRandomChar('alphabet', 8)
            self.step.genStep("Create a new template group %s" % self.groupname)
            self.tg.saveAsTempGroup(self.groupname)
            
            self.step.genStep("Configure a template")
            self.config()
            
            self.step.genStep("Apply the template to all appliances")
            self.active_temp = self.tg.activeTemplate()
            self.tg.applyTemp(self.active_temp)
            
            self.step.genStep("Open the report tab and click 'Refresh' or 'Refresh from appliance'")
            TabNav().switch(self.report.menu_nav[1])
            
        time.sleep(10)
        if 'button def_select_an_action' in self.report.el:
            self.step.genStep("Click '%s' link." % self.report.el['link refresh_from_app'])
            self.report.be.button(ui_name=self.report.el['button def_select_an_action']).click(1)
            self.report.be.link(ui_name=self.report.el['link refresh_from_app']).click(1)
            self.report.waitProgressBarInvisiable()
        elif 'button def_refresh' in self.report.el:
            self.step.genStep("Click '%s' button." % self.report.el['button def_refresh'])
            self.report.be.button(ui_name=self.report.el['button def_refresh']).click(3)
            self.report.waitProgressBarInvisiable()
        
        if self.file_title != 'Audit Logs Report':
            self.report.waitProgressBarInvisiable()
        self.sel_session.execute(self.rm_downloads)
        self.step.genStep('Click "%s" button.' % self.report.el['button def_export'])
        self.report.be.button(ui_name=self.report.el['button def_export']).click(20)
        
        files = self.sel_session.execute(self.ls_downloads).split()
        self.step.genStep('Verify a csv file is downloaded and the file name is correct.')
        raw_time = self.sel_session.execute(self.query_time)
        self.exp_time = datetime.strptime(raw_time, self.time_fmt)
        assert_equal(len(files), 1)
        act_fname = os.path.basename(files[0])
        exp_fname = datetime.strftime(self.exp_time, self.file_name)
        self.step.genInfo('Exp name: %s, Act name: %s.' % (exp_fname, act_fname))
        assert_equal(exp_fname, act_fname)
        
        self.step.genStep('Verify the file content.')
        self.content = [row for row in csv.reader(io.StringIO(self.sel_session.execute(self.cat_downloads)))]
        self.step.genInfo('self.content================%s.'% self.content)
        self.step.genInfo('self.content[1]================%s.'% self.content[1])
        self.content[1] = [''.join(self.content[1])] 
        self.step.genInfo('Content: %s.' % self.content)
        
        self.verifyTitleTime()
        self.parseTable()
        self.verifyTable()
        
        self.after()
    def tearDown(self):
        try:
            self.sel_session.execute(self.rm_downloads)
            self.sel_session.close()
            if self.config_req:
                self.report.be.text(ui_name=self.report.el['text def_link_template']).click(10)
                self.restore()
                self.tg.applyTemp(self.active_temp)
                self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
