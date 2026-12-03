import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vrf_zone_datapath_temp import SystemVrfZoneDatapathTemp

pytestmark = [
    pytest.mark.test_vrf_zbf_selfgen_selfdest,
    pytest.mark.test_tc30_verify_ping_I_interface_with_ip_mgmtip_configured
]
class test_tc30_verify_ping_I_interface_with_ip_mgmtip_configured(SystemVrfZoneDatapathTemp, TestCase):
    """
    SPATMN-8384: Testcase automated for TE-1526
    Verify ping -I <interface> <dest_IP>  with ip mgmt-ip configured on loopback interface, where destination ip is
    an ip apart from next hop ip.
    Features: loopback, ip mgmt-ip, ping with interface

    author: Nithya Veluswamy
    Category/group:Routing
    Feature: Managemnet-Service
    Task-id : TE-1526
    BUG id : VXOA-87341

    Supported version: 9.x.x.x

    Test steps:

    1. Create loopback interface on ECVA and configure IP address on it.
    2. Confirm no ip mgmt-ip is configured on ECVA
    3. Ping to ECVB wanem interface IP with -I interface option
    4. Verify ping -I <interface_name> <dest_IP> when lo0 interface is not configured as ip mgmt-ip
        should be successful.
    5. Configure lo0 as ip mgmt-ip on ECVA
    6. Ping to ECVB wanem interface IP with -I interface option
    7. Verify ping -I <interface_name> <dest_IP> when lo0 interface is configured as ip mgmt-ip should be successful.
    8. Configure no ip mgmt-ip on ECVA
    9. Ping to ECVB wanem interface IP with -I interface option
    10. Verify ping -I <interface_name> <dest_IP> when lo0 interface is not configured as ip mgmt-ip should be successful.
    11. Configure no ip mgmt-ip on ECVA
    12. Delete loopback interface on ECVA

    """

    def init(self):
        self.zones = ["Default"]
        self.label = self.getLabel(self.sp1, interface_type=self.interface_type[0], label_name=self.all_lan_labels[1])
        self.vrfs_1 = ["Default"]


    def test_tc30_verify_ping_I_interface_with_ip_mgmtip_configured(self):

        self.step.genStep(("Create loopback interface on ECVA and configure IP address " + lab_credentials.get('ip_2374') + " on it."))
        self.addloopback_vrf(sps=[self.sp1], label=self.label, zone=self.zones[0], vrf=self.vrfs_1[0])

        self.step.genStep("Configure no ip mgmt-ip on ECVA")
        self.allspsessions[0].execute('conf t')
        self.allspsessions[0].execute('no ip mgmt-ip')
        self.allspsessions[0].execute('end')

        self.step.genStep("Ping to ECVB wan0 interface IP with -I interface option")
        ping_output1 = self.allspsessions[0].execute('ping -I %s %s -c 2' % (self.apply_vrf_interface2, self.tb_params['wanem_eth2_ip']))

        self.step.genStep("Verify ping -I <interface_name> <dest_IP> when lo0 interface is not configured as ip mgmt-ip should be successful.")
        assert_true("2 packets transmitted, 2 received" in ping_output1, "Ping failed")

        self.step.genStep("Configure lo0 as ip mgmt-ip on ECVA")
        self.allspsessions[0].execute('conf t')
        self.allspsessions[0].execute('ip mgmt-ip %s' % self.loopbackip)
        self.allspsessions[0].execute('end')

        self.step.genStep("Ping to ECVB wanem interface IP with -I interface option")
        ping_output2 = self.allspsessions[0].execute('ping -I %s %s -c 2' % (self.apply_vrf_interface2, self.tb_params['wanem_eth2_ip']))

        self.step.genStep("Verify ping -I <interface_name> <dest_IP> when lo0 interface is configured as ip mgmt-ip should be successful.")
        ########### To be changed after bug fix"
        assert_true("2 packets transmitted, 2 received" in ping_output2,
                    "Ping to ip apart from Next Hop failed with ip mgmt-ip Configuration, Bug for reference VXOA-87341")

        self.step.genStep("Configure no ip mgmt-ip on ECVA")
        self.allspsessions[0].execute('conf t')
        self.allspsessions[0].execute('no ip mgmt-ip')
        self.allspsessions[0].execute('end')

        self.step.genStep("Ping to ECVB wan0 interface IP with -I interface option")
        ping_output1 = self.allspsessions[0].execute('ping -I %s %s -c 2' % (self.apply_vrf_interface2, self.tb_params['wanem_eth2_ip']))

        self.step.genStep("Verify ping -I <interface_name> <dest_IP> when lo0 interface is not configured as ip mgmt-ip should be successful.")
        assert_true("2 packets transmitted, 2 received" in ping_output1, "Ping failed")

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.step.genStep("Configure no ip mgmt-ip on ECVA")
            self.allspsessions[0].execute('conf t')
            self.allspsessions[0].execute('no ip mgmt-ip %s' % self.loopbackip)
            self.allspsessions[0].execute('end')
            self.step.genStep("Delete loopback interface on ECVA")
            self.deleteLoopback(sp=self.sp1, interfaces=[self.loopbackint])

            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)