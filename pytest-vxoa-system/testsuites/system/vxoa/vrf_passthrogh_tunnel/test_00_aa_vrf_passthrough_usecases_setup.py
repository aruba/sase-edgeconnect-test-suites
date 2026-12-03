import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.VRF_PassThroughTunnels,
    pytest.mark.test_00_aa_vrf_passthrough_usecases_setup
]
class TestVrfPassthroghUsecasesSetup(SystemVrfPassThroughTunnelTemp, TestCase):
    """
    VXOA-57554-
    Setup for vrf pass through tunnels .
    1. Enable and Create segments (Red), enables subnets sharing
    2. Add zones.
    3. Update deployment page for both appliances to default.
    4. Configure HA and VRRP between app. ecva and ecvb
    5. Create BIO and apply BIO
    author: Natasha
    """

    def test_00_aa_vrf_passthrough_usecases_setup(self):
        self.add_segments(segments=['Red'])
        self.enableSubnetSharing_vrf(self.sps)
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=[self.drive_data["apply_vrf_interface"][0]], vrfs=["Default"], zones=["Default"])
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=[self.drive_data["apply_vrf_interface"][0]], vrfs=["Default"], zones=["Default"])
        self.update_deployment_profile_vrf(self.sp3, only_vrf_update=True, interfaces=[self.drive_data["apply_vrf_interface"][0]], vrfs=["Default"], zones=["Default"])
        # if compareApplianceVersion(self.spsessions[0], '<redacted-ip>'):
        #     json_data = '''["%s","%s"]''' % (self.nepk1, self.nepk2)
        #     json_data = json.loads(json_data)
        #     postGmsRestSession(GmsRestURL.CLUSTER_INIT_EDGEHA, json_data)

        self.step.genStep('Configure VRRP on appliance on spa and spb.')
        vrrp_cmds_spa = [("interface lan0 vrrp 50 ip " + lab_credentials.get('ip_0700')),
                       "interface lan0 vrrp 50 admin up",
                       "interface lan0 vrrp 50 priority 128"]
        for cmd in vrrp_cmds_spa:
            self.spsessions[0].execute(cmd)
        vrrp_cmds_spb = [("interface lan0 vrrp 50 ip " + lab_credentials.get('ip_0700')),
                         "interface lan0 vrrp 50 admin up",
                         "interface lan0 vrrp 50 priority 118"]
        for cmd in vrrp_cmds_spb:
            self.spsessions[1].execute(cmd)

        self.createBIO_vrf()


        rest = GmsRest()
        wanLables = rest.getWANLabels()
        if 'MPLS1' in wanLables:
            self.create_label(type="wan", name="MPLS1")
        elif 'MPLS2' in wanLables:
            self.create_label(type="wan", name="MPLS2")
        elif 'INET1' in wanLables:
            self.create_label(type="wan", name='INET1', active=True, topology=0)

        self._add_Lan_WAN_label(interface="wan0", sp=self.sps[1], lable="MPLS2", type="wan")
        self._add_Lan_WAN_label(interface="wan0",sp=self.sps[2],lable="MPLS1",type="wan")
        self._add_Lan_WAN_label(interface="wan1", sp=self.sps[2], lable="INET1", type="wan")
        self._add_Lan_WAN_label(interface="wan2", sp=self.sps[2], lable="MPLS2", type="wan")
        self._add_Lan_WAN_label(interface="wan0", sp=self.sps[0], lable="MPLS1", type="wan")
        self._add_Lan_WAN_label(interface="wan1", sp=self.sps[0], lable="INET1", type="wan")

        self.createHAgroup(HAdetail=None, appliance1=self.sp1['name'], appliance2=self.sp2['name'])
        #
        # self.step.genStep("Add RED zone")
        # zone = {
        #     "1": {
        #         "name": "Red"
        #     }
        # }
        # postGmsRestSession(GmsRestURL.ZONES,zone)

        time.sleep(600)  # to let tunnels up










