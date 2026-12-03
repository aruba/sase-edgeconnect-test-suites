import pytest
from api.common.apmgm_dependency import *
import random
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.qospolicy,
    pytest.mark.test_qospolicy_mc_set_actions
]
class TestQosPolicyMcSetActions(FlowsHelpers,unittest.TestCase):
    """
    sel-1233:Verify a flow matched some criteria can be route to correct destination.
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.page = QoS()
        self.els = dict(list(self.page.el.items()) + list(self.page.be.el['vxoa_conf_policy'].items()))
        self.tgs_info = createAllTgInfos()
        self.ports = ['9090']
        self.protocol = random.choice(['tcp', 'udp'])

    def test_qosPolicyMcSetActions(self):
        tc = random.choice(self.drive_data['tc'])
        lan = random.choice(self.drive_data['lan'])
        wan = random.choice(self.drive_data['lan'])

        self.step.genStep('Click button "Add Rule" to add a new rule.')
        self.page.tb.delete()
        self.page.be.button(ui_name=self.els['button add_rule']).click()

        self.step.genStep('Set protocol as tcp. Set IP/Subnet:IP address of tga. Set Port:9090, and then set sections.')
        summary = "Protocol "+ self.protocol + ", Source IP/Subnet " + self.tgs_info[0]['datapath_ip'].strip()+'/'+'32' + ",  Dest IP/Subnet "+ self.tgs_info[1]['datapath_ip'].strip()+'/'+'32' + ",  Port "+ self.ports[0]

        self.entry_val_orig = {self.page.el['table hdr_match_criteria']: summary,
                               self.page.el['table hdr_tc']: tc,
                               self.page.el['table hdr_lan']: lan,
                               self.page.el['table hdr_wan']: wan}
        self.page.tb.set(row=1,value=self.entry_val_orig)

        self.page.be.button(ui_name=self.els['button apply']).click()
        self.page.waitWaitingDialogInvisiable()
        time.sleep(10)
        self.step.genStep("Generate a flow")
        sendTrafficsOnPortsByIperf(self.tgs_info[0], self.tgs_info[1], self.ports, self.protocol)
        time.sleep(10)
        self.step.genStep("Get the flow detail from the Rest.")
        detail = self.getFlowDetailRest(val=self.ports[0], other_app='no')['General']['QoS']
        self.step.genInfo("detail====%s."%detail)

        self.step.genStep("Verify the UI data equals to the rest data.")
        time.sleep(30)
        #assert_true(detail['Traffic Class Configured'].strip() in tc)
        assert_equal(detail['LAN DSCP Configured'].strip(), lan.strip())
        assert_equal(detail['WAN DSCP Configured'].strip(), wan.strip())

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.page.tb.delete()
            self.page.be.button(ui_name=self.els['button apply']).click()
            abortSendTrafficsByIperf(self.tgs_info[0], self.tgs_info[1])
            clearAllTgInfos(self.tgs_info)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
