import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.saasoptimizationtab,
    pytest.mark.test_saasoptimizationtab_monitoring_export
]

class TestSaasoptimizationTabMonitoringExport(ReportExportTemp,unittest.TestCase):
    """
    Verify correct data will be exported when clicking "Export" button in monitioring page
    author: zzhou
    """
    def init(self):
        self.report = SaasoptimizationTab(default_view=False)
        self.file_name = 'saasOptimizationMonitorReport-%m-%d-%Y.csv'
        self.file_title = 'SaaS-OptimizationMonitoring Report'
        self.columns = ([self.report.el['table rtt'],self.report.el['table ping_method'],self.report.el['table ping_port']], False)
        
    def before(self):
        self.step.genStep("Select all appliances")
        tree = DynaTree()
        tree.select(tree.el['link tree_root'])
        
        self.step.genInfo("open the template ")
        Menu().open(self.tg.menu_nav[0],self.tg.menu_nav[1])

        self.groupname = genRandomChar('alphabet', 8)
        self.els = dict(list(self.tg.be.el["gms_templates"].items()) + list(self.tg.be.el["gms_templates_saasoptimation"].items()))
        
        self.step.genStep("Create a new template group and switch to template %s" % self.els["link tn_saas_optimization"])
        self.tg.addTempGroup(self.groupname)
        self.tg.switchTemplate(self.els["link tn_saas_optimization"])

        self.step.genStep("Configure a template,enable the saas optimization")
        self.tg.be.checkbox(ui_name=self.tg.be.el['gms_templates_saasoptimation']['checkbox def_enable_saas_opt']).set(True)
        time.sleep(5)
        self.tg.tb.set(row=1, value={self.tg.be.el['gms_templates_saasoptimation']['table hdr_optimize']:True})
        self.tg.tb.set(row=2, value={self.tg.be.el['gms_templates_saasoptimation']['table hdr_advertise']:True})
            
        self.step.genStep("Apply the template to all appliances")
        self.tg.applyTemp(self.els["link tn_saas_optimization"])
            
        self.step.genStep("Open the report tab")
        TabNav().switch(self.report.menu_nav[1])  
        
        self.step.genStep("click monitor button") 
        self.report.be.button(ui_name=self.report.el['button def_monitor']).click(1)
    
    def verifyTable(self):
        self.step.genInfo('Exp header: %s, Act header: %s.' % (self.exp_header, self.act_header))
        assert_equal(self.exp_header, self.act_header)
        
        for data in self.exp_data:
            data[5] = data[5].split()[0]
            
        for data in self.act_data:
            data[5] = data[5].split()[0]

        self.step.genInfo('Exp data: %s, Act data: %s.' % (self.exp_data, self.act_data))
        assert_true(assertRecordsEqual(self.exp_data, self.act_data))

    def test_SaasoptimizationtabMonitoringExport(self):
        self.reportExportTemp(config_req=False)

    def tearDown(self):
        try:
            self.sel_session.execute(self.rm_downloads)
            self.sel_session.close()
            Menu().open(self.tg.menu_nav[0],self.tg.menu_nav[1])
            self.tg.delTempGroup(self.groupname)
            self.tg.applyTemp(self.els["link tn_saas_optimization"])
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

