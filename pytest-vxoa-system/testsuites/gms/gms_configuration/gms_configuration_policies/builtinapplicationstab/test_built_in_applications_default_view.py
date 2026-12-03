import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.builtinapplicationstab,
    pytest.mark.test_built_in_applications_default_view,
    pytest.mark.sanity_test
]
class TestbuiltinapplicationstabDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    sel-1354:Verify the default view of Built-in Applications
    author: llei
    """
    def init(self):
        self.report = BuiltinApplicationstab()
        self.app1 = ApMgmGlobals.getAppliance()
        self.exp_btn_status={}

    def before(self):
        self.el_section = self.report.be.icon(attr=self.report.el['icon whole'],ignore_hidden=True).xpath
        self.tree.select("%s (%s)" % (self.app1['mgmt_addr'], self.app1['name'].upper()))

    def after(self):
        self.step.genStep("Select two appliances, the messag of 'Please select only one appliance' is displayed.")
        self.tree.select(self.tree.el['link tree_root'])
        self.report.be.text(ui_name=self.report.el['text one_appliance_msg']).is_displayed()
        self.step.genStep("Disselect two appliances, the messag of 'Please select only one appliance' is displayed.")
        self.tree.disselect(self.tree.el['link tree_root'])
        self.report.be.text(ui_name=self.report.el['text one_appliance_msg']).is_displayed()

    def test_builtinapplicationstabDefaultView(self):
        self.reportDefaultViewTemp()
