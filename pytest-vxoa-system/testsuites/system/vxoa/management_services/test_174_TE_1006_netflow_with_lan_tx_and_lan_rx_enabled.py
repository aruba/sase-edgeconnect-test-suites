import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_mgmt_svcs_temp import SystemVrfMgmtSvcsTemp
import time


pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_mini_reg,
    pytest.mark.test_174_Te_1006_netflow_with_lan_tx_and_lan_rx_enabled
]
class test_174_Te_1006_netflow_with_lan_tx_and_lan_rx_enabled(SystemVrfMgmtSvcsTemp, TestCase):
    """
    Verify appliance is sending LAN tx/rx flows to netflow server when lan_tx/lan_rx turned on.
    author : sselvaraj
    """
    def init(self):
        self.port = self.drive_data['port']
        self.nfcollector_ip = self.local_tg2_dpip
        self.tg_server = createSpecificTgInfos([self.drive_data["local_tgs"][1]], 'full')[0]
        self.tg_client = createSpecificTgInfos([self.drive_data["local_tgs"][2]], 'full')[0]

    def test_174_Te_1006_netflow_with_lan_tx_and_lan_rx_enabled(self):
        """
        Enable netflow with lan_tx & lan_rx enabled in appliance.
        Configure netflow collector in tg.
        Send lan-to-lan traffic.
        Verify the netflowdump where flow entries should be seen.
        """
        self.step.genStep('Enable netflow in the appliance {} and disable lan_tx and lan_rx'.format(self.sp1["name"]))
        self.configureNetflowCollector(self.sp1, self.nfcollector_ip)
        expected_data = {'enable': True,
                         'if_lan_rx': True,
                         'if_lan_tx': True,
                         'if_wan_rx': True,
                         'if_wan_tx': True,
                         'ipaddr1': self.nfcollector_ip}
        self.step.genStep("{}: Change {} interface vrf to Default".format(self.sp1["name"], self.dep_interfaces[3]))
        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.dep_interfaces[3]],
                                           vrfs=["Default"], only_vrf_update=True)
        time.sleep(60)
        self.verify_netflow_config(self.sp1, expected_data)
        self.nfcollector_sess = self.tg_server['tgsess']
        assert_true(self.verifyNetflowMgmtSvc(self.nfcollector_sess, verify_flow=False))

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.step.genInfo("{}: Revert back {} interface vrf to {}".format(self.sp1["name"], self.dep_interfaces[3],
                                                                          self.dep_vrfs[3]))
        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.dep_interfaces[3]],
                                           vrfs=[self.dep_vrfs[3]], only_vrf_update=True)
        time.sleep(60)
        self.removeNetflowCollector(self.sp1)
