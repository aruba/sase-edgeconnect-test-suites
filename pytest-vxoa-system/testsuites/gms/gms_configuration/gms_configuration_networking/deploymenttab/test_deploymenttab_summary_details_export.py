import pytest
from api.common.gms_dependency import *
from datetime import datetime,timedelta
import csv,io

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.deploymenttab,
    pytest.mark.test_deploymenttab_summary_details_export
]
class TestDeploymentTabSummaryDetailsExport(unittest.TestCase):
    """
    Verify "Export" field can filter correctly in Deployment-summary Deployment Details page
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tree = DynaTree()
        self.report = DeploymentTab()
        
    def verifyTitleTime(self):
        self.act_title = self.content[0][0]
        self.step.genInfo('Exp title: %s, Act title: %s.' % (self.exp_title, self.act_title))
        assert_equal(self.exp_title, self.act_title)
        time_str = self.content[1][0].split()
        self.act_time = datetime.strptime("%s %s %s %s %s" % (time_str[2], time_str[3][0:-2], time_str[4], time_str[5], time_str[6]), '%b %d %Y %I:%M:%S %p')
        self.step.genInfo('Exp time: %s, Act time: %s.' % (self.exp_time, self.act_time))
        assert_true(self.exp_time - self.act_time < timedelta(seconds=25))    
    
    def parseTable(self):
        if self.columns[1]:
            self.exp_header = [x for x in self.report.d_tb.header if x in self.columns[0]]
        else:
            self.exp_header = [x for x in self.report.d_tb.header if x not in self.columns[0]]
        self.exp_data = self.report.d_tb.data(columns=self.exp_header)
        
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
                elif "No" in data: data[data.index("No")] = 'false'
                else: break
        self.step.genInfo('Exp data: %s, Act data: %s.' % (self.exp_data, self.act_data))
        assert_true(assertRecordsEqual(self.exp_data, self.act_data))
                
    def test_DeploymentTabSummaryDetailsExport(self):
        this_app = ApMgmGlobals.getAppliance()
        this_app_ip = this_app['mgmt_addr']
        this_app_name = this_app['name'].upper()
        this_app_node = this_app_ip + ' (' + this_app_name + ')'
        self.tree.select(this_app_node)
    
        self.step.genStep('Open the Deployment-details directly.')
        gms_menu = Menu()
        gms_menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        self.sel_session = session.Traffic_Generator(GmsTestGlobals.getSelServer())
        
        self.step.genStep('Click the details image, go to the details page.')
        row_xpath = self.report.tb.select(column=self.report.el['table s_details'],row=1,click=None)
        self.report.be.icon(attr=self.report.el['icon detail'], section=row_xpath['xpath']).click(1)
        
        self.sel_session.execute('rm -rf ~/Downloads/*.csv')
        self.step.genStep('Click "%s" button.' % self.report.el['button export'])
        self.report.be.button(ui_name=self.report.el['button export'],section=self.report.el['text deployment_details']).click(20)
        
        self.exp_title = 'Deployment Details of Appliance '+ this_app_name +' Report'
        self.columns = ([self.report.el['table d_interface'],self.report.el['table d_label'],self.report.el['table d_ip_mark'],self.report.el['table d_wan_lan_side'],self.report.el['table d_next_hop'],self.report.el['table d_public_ip'],self.report.el['table d_shaping_inbound'],self.report.el['table d_shaping_outbound'],self.report.el['table d_nat'],self.report.el['table d_harden'],self.report.el['table d_dhcp']], True)
        
        files = self.sel_session.execute('ls ~/Downloads/*.csv').split()
        self.step.genStep('Verify a csv file is downloaded and the file name is correct.')
        raw_time = self.sel_session.execute('date +"%F %T"')
        self.exp_time = datetime.strptime(raw_time, '%Y-%m-%d %H:%M:%S')
        assert_equal(len(files), 1)
        act_fname = os.path.basename(files[0])
        exp_fname = datetime.strftime(self.exp_time, 'DeploymentReport-'+ this_app_name +'-%m-%d-%Y.csv')
        self.step.genInfo('Exp name: %s, Act name: %s.' % (exp_fname, act_fname))
        assert_equal(exp_fname, act_fname)
        
        self.step.genStep('Verify the file content.')
        self.content = [row for row in csv.reader(io.StringIO(self.sel_session.execute('cat ~/Downloads/*.csv')))]
        self.content[1] = [''.join(self.content[1])] 
        self.step.genInfo('Content: %s.' % self.content)
        
        self.verifyTitleTime()
        self.parseTable()
        self.verifyTable()
        self.report.be.button(ui_name=self.report.el['button close'],section=self.report.el['text deployment_details']).click(1)

    def tearDown(self):
        try:
            self.sel_session.execute('rm -rf ~/Downloads/*.csv')
            self.sel_session.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
