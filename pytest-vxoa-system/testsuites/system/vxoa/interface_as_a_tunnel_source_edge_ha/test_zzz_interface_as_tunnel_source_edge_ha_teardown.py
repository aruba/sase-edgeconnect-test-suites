import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.cli.configurationcli import *

pytestmark = [
    pytest.mark.system_test_vxoa_interface_as_tunnel_source_edge_ha,
    pytest.mark.test_zzz_interface_as_tunnel_source_edge_ha_teardown
]

class test_zzz_interface_as_tunnel_source_edge_ha_teardown(InterfaceAsTunnelSourceTemp, TestCase):
    """
    Teardown File for Edge HA testcases under ESW-921: Interface as Tunnel Source and DORA Process Restart

    Supported Version: <redacted-ip>+
    Category/group: Tunnel
    Feature: Interface as Tunnel Source and DORA Process Restart

    author: nikhitha

    steps:
    1. Delete BIOS
    2. Remove VRRP convergence routes from both source and destination TGs
    3. Restore DHCP configuration from WANEM
    4. Disable Restart DHCP on Appliances
    5. Restore original deployment on all Appliances
    6. Close all appliances, WANEM and TG sessions in tearDown
    """
    def init(self):
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        a_ne = [x for x in appliances if x['hostName'].endswith('A')][0]['id']
        b_ne = [x for x in appliances if x['hostName'].endswith('B')][0]['id']
        self.sp_nepk = [a_ne, b_ne]

        self.vrrp_rest_type = 'vxoa'

        self.src_tg = 'TGA1'
        self.dst_tg = 'TGC2'
        self.tgs_name = [self.src_tg, self.dst_tg]

        self.master_prirority = self.drive_data['priority'][0]
        self.backup_prirority = self.drive_data['priority'][1]
        self.beyond9600 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0444')))

    def test_zzz_interface_as_tunnel_source_edge_ha_teardown(self):
        self.step.genStep("Delete BIOS ")
        self.removeBIO()

        self.step.genStep("Remove VRRP convergence routes from both source and destination TGs")

        for tg in self.tgs:
            if tg['name'].endswith(self.src_tg):
                ip1 = self.tb_params['VRRP_AB-IP']
                subnet1 = ".".join(self.tb_params[self.dst_tg + '-ETH1'].split(".")[:3])

                cmd_list = [f"ip route del 0.0.0.0/0 via {ip1}",
                            f"ip route del {subnet1}.0/24 via {ip1} dev eth1"]
                for cmd in cmd_list:
                    result = tg['tgsess'].execute(cmd)
                    self.step.genInfo(f"{cmd} : {result}")

            elif tg['name'].endswith(self.dst_tg):
                ip2 = self.tb_params['ECVC-LAN2']
                subnet2 = ".".join(self.tb_params[self.src_tg + '-ETH1'].split(".")[:3])
                cmd_list = [f"ip route del 0.0.0.0/0 via {ip2}",
                            f"ip route del {subnet2}.0/24 via {ip2} dev eth1"]
                for cmd in cmd_list:
                    result = tg['tgsess'].execute(cmd)
                    self.step.genInfo(f"{cmd} : {result}")

        HAdetail = {}
        postGmsRestSession(GmsRestURL.HAGROUPS, HAdetail)
        time.sleep(60)

        self.step.genStep("Restore DHCP configuration from WANEM")
        self.removeWanemDhcpdServices(intf_mode='dhcpv6')
        self.removeWanemDhcpdServices(intf_mode='dhcpv4')

        self.step.genStep("Disable Restart DHCP on Appliances")
        self.enableDisableRestartDhcp(sp=self.sps[0], enable=False)
        self.enableDisableRestartDhcp(sp=self.sps[1], enable=False)

        self.step.genStep("Restore original deployment on all Appliances")
        self.restoreDeployment(self.sps[0])
        self.restoreDeployment(self.sps[1])
        self.restoreDeployment(self.sps[2])

    def tearDown(self):
        try:
            self.step.genInfo('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
            self.step.genStep('Close wanem session.')
            closeWanemCliSession(self.wanem_sess)
            self.step.genStep("Clear all TG Infos")
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


