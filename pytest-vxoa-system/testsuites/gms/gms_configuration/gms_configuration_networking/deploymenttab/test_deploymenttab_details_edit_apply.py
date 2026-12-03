import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.deploymenttab,
    pytest.mark.test_deploymenttab_details_edit_apply
]
class TestDeploymentTabDetailsEditApply(GmsEditApplyTemp,unittest.TestCase):
    """
    Verify button "Apply" of Edit dialog in Deployment - Details Tab works well.
    author: llei
    """
    def init(self):
        self.dp = DeploymentProfiles()
        self.report = DeploymentTab(False)
        self.report.vel = self.report.be.el['vxoa_conf_deployment']
    
    def before(self):
        self.step.genStep('Click on button "%s" to change view.' % self.report.el['button def_summary'])
        self.report.be.button(ui_name=self.report.el['button def_details']).click(1)
    
    def config(self):
        rest = GmsRest()
        lan_labels = list(rest.getLANLabels().keys())
        ran_lan = random.choice(lan_labels)
        wan_labels = list(rest.getWANLabels().keys())
        ran_wan = random.choice(wan_labels)
        bridge1_config = [[['lan0',ran_lan,'',ran_wan,'Allow All',True,'wan0']]]
        if_shaper = [[random.randint(1,1000),random.randint(1,1000)]]
        self.dp.configBridgeProfile(bridge1_config)
        self.dp.configIfShaper(if_shaper)

        self.conf_settings = [self.app_name, 'Bridge', ran_wan, ran_lan]
        self.conf_settings = [self.app_name, 'lan0', ran_lan, '', 'LAN', '', '', '0', '0', 'No', 'N/A', 'No']
        self.step.genInfo('self.conf_settings ====== "%s"' % self.conf_settings)

    def restore(self):
        spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        setSystemMode(spsession, 'bridge')
        spsession.close()

    def rebootAppliance(self):
        time.sleep(30)
        self.report.be.button(ui_name=self.report.el['button def_refresh']).click()
    
    def test_DeploymentTabDetailsEditApply(self):
        self.gmsEditApplyTemp()

