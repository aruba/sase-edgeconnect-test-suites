import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.VRF_ipsla,
    pytest.mark.test_ipsla_ping_data_disablesubnetsharing_interval_30_vrf
]
class TestIpslaPingDataDisableSubnetSharingInterval30vrf(system_vxoa_ipsla_vrf_temp,SystemVxoaVRFTemp,TestCase):
    """
    VXOA: IP SLA - Ping monitor - set monitor type=ping; address =X.X.X.X; Interface= data ; keep-alive/up threshold/down threshold/interval = 1/1/30/30 sec;down-action=disable tunnel & up-action=enable tunnel
    author: Natasha
    """

    def init(self):
        self.interval = self.drive_data['interval'][1]
        self.attributes_type = self.drive_data['attributes_type'][2]
        self.action_port = self.drive_data['action_port'][1]
        self.dn_action = self.drive_data['dn_action'][3]
        self.mgr_ip_monitor = self.drive_data['mgr_ip_monitor'][0]
        self.opr_ip_monitor = self.drive_data['opr_ip_monitor'][0]
        self.up_action = self.drive_data['up_action'][0]
        self.monitor_label = 'Data'
        self.monitor_type = self.drive_data['monitor_type'][1]

        self.vrf_init()
        self.interface = [[self.drive_data["apply_vrf_interface"][2]], [self.drive_data["apply_vrf_interface"][0]]]
        self.enableSubnetSharing_vrf(self.sps)
        self.update_deployment_profile_vrf(self.sps[0], only_vrf_update=True, interfaces=self.interface[0], vrfs=["Red"], zones=["Default"])
        self.update_deployment_profile_vrf(self.sps[1], only_vrf_update=True, interfaces=self.interface[0], vrfs=["Red"], zones=["Default"])


    def checkDownResults(self):
        response = self.spsessions[1].execute("show subnet learned")
        metric = re.findall(r'(\d+.*?):',response)
        if metric:
            assert_true(False, '"disable subnet sharing" does not work.')
        else:
            self.step.genStep('"disable subnet sharing" works well.')

    def checkUpResults(self):
        response = self.spsessions[1].execute("show subnet learned")
        metric = re.findall(r'(\d+.*?):',response)
        for i in range(len(metric)):
            if metric[i]:
                self.step.genStep('%s subnet learned from peer' % metric[i])
            else:
                assert_true(False, '"disable subnet sharing" does not work.')

    def test_ipsla_ping_data_disablesubnetsharing_interval_30_vrf(self):
        self.systemVxoaIPSLAvrfTemp()

    def tearDown_Case(self):
        self.route_sess.execute("ifconfig eth1 up")
        if hasattr(self, "pt_name"):
            self.deletePassthroughTunnel()
        for i, sess in enumerate(self.spsessions):
            self.step.genStep('Delete Tunnel on appliance')
            self.sess.execute('no interface tunnel %s' % self.tunnel_names)
            time.sleep(2)
        self.update_deployment_profile_vrf(self.sps[0], only_vrf_update=True, interfaces=self.interface[0], vrfs=["Default"], zones=["Default"])
        self.update_deployment_profile_vrf(self.sps[1], only_vrf_update=True, interfaces=self.interface[0], vrfs=["Default"], zones=["Default"])
        deleteTunnel([self.spsessions[1], self.spsessions[0]], wait_time=15)