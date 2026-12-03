import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.saasoptimizationtab,
    pytest.mark.test_saasoptimizationtab_monitoring_refresh
]

class TestSaasoptimizationTabMonitoringRefresh(ReportRefreshTemp, unittest.TestCase):
    """
    Verify correct data will be displayed when clicking "Refresh" button in monitoring tab page
    author: zzhou
    """
    def init(self):
        self.report = SaasoptimizationTab(default_view=False)
        
    def before(self):
        self.exp_msg = self.report.el['text fail_to_get_data'] % self.app2['name'].upper()
        self.tg = TemplateGroups()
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
        
    def getUIReport(self):
        time.sleep(2)
        self.ui_rep = self.report.tb.data(columns=[self.report.el['table location'],self.report.el['table rtt'],self.report.el['table rtt_threshold'],self.report.el['table ping_method'],self.report.el['table ping_port']],included=False)

    def tearDown(self):
        try:
            Menu().open(self.tg.menu_nav[0],self.tg.menu_nav[1])
            self.tg.delTempGroup(self.groupname)
            self.tg.applyTemp(self.els["link tn_saas_optimization"])
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

        
    def test_SaasoptimizationTabMonitoringRefresh(self):
        self.reportRefreshTemp(config_req=False)

