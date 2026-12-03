import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import ipaddress

pytestmark = [
    pytest.mark.systemtest_vxoa_55685,
    pytest.mark.bgp_cfd_nonvrf
]
class test_vxoa_55685(SystemVxoaBGPCFD, TestCase):
    '''
    VXOA-60369: TE-770 VXOA-55685 BGP peer not UP using [any] interface only UP with interface specified
    author: rbaranwal
    Steps:
    2. Configure the interface lan2 in the deployment page of appliance ecva.
    3. Configure lo 1 on ecva with ip address
    4. Configure lo 1 on VR device with ip address
    5. Configure ospf between VR and ecva appliance on connected interface.
    6. Enable ospf on lo 1 of VR and lo 1 of ecva.
    7. Verify that ospf is up between VR and ecva.
    8. Configure ebgp multihop session between loopback interfaces of VR and ecva using interface lo 1 under bgp page for local interface column
    9. Check the ebgp multihop session is up between VR and ecva.
    10. Configure loopback interfaces lo 2 , lo 3 , lo 4 on VR devices with ip address and advertise these ip addresses on bgp using network command. Also configure redistribute connected under router bgp of VR
    11. Now bring down the bgp session on ecva by selecting admin down in bgp page. Verify that bgp session is in admin down state
    12. Now change the local interface to any on bgp page of ecva and apply it.
    13. Now bring up the bgp session by selecting UP as admin status of bgp page.
    14. Verify that bgp session is established again between VR and ecva.
    '''
    def init(self):
        self.priority = '5'
        self.bgp_default=self.drive_data['Bgp_default']
        self.sp_ix_d = int(self.bgp_default[0])
        self.vr_ix_d = int(self.bgp_default[1])
        self.loopback_data = {"lo1": {"admin": True, "ipaddr": (lab_credentials.get('ip_0168')),"nmask": 32,"zone": 0}}
        self.appliance_config = {'asn': '100', 'rtr_id': (lab_credentials.get('ip_0013'))}
        self.bgp_config_neigh_appliance = {"remote_as": 200, 'n_ip': (lab_credentials.get('ip_0149')),
                                           'type': 'branch', 'rtmap_inbound': 'default_rtmap_bgp_inbound_br',
                                           'rtmap_outbound': 'default_rtmap_bgp_outbound_br'}

        self.bgp_config_vr = ['router bgp 200', ' bgp log-neighbor-changes', ('neighbor ' + lab_credentials.get('ip_0168') + ' remote-as 100'),
                              ('neighbor ' + lab_credentials.get('ip_0168') + ' ebgp-multihop 255'), ('neighbor ' + lab_credentials.get('ip_0168') + ' update-source Loopback1'),
                              'redistribute connected', 'redistribute static', 'exit', 'exit']

        self.ospf_enable_appliance = {"enable": True, "routerId": (lab_credentials.get('ip_0013')),
                                      "redistMapToOSPF": "default_rtmap_to_ospf"}
        self.ospf_interfaces_config = {
            "lan1":{
                "self":"lan1","cost":1,"area":("0.0.0.0"),"comment":"","priority":1,"transmitDelay":1,
                "retransmitInterval":4,"helloInterval":10,"deadInterval":40,"authKey":"","md5Password":"",
                "md5Key":0,"authType":"None","adminStatus":True},
            "lo1":{
                "self":"lo1","cost":1,"area":("0.0.0.0"),"comment":"","priority":1,"transmitDelay":1,
                "retransmitInterval":4,"helloInterval":10,"deadInterval":40,"authKey":"","md5Password":"",
                "md5Key":0,"authType":"None","adminStatus":True}}

        self.ospf_config_VR = ['router ospf 1', 'interface lo 1', ('ip address ' + lab_credentials.get('ip_0149') + ' 255.255.255.255'),
                               'ip ospf 1 area 0', 'interface GigabitEthernet1', 'ip ospf 1 area 0', 'exit', 'exit']

    def test_vxoa_55685(self):
        self.step.genStep("Clear BGP configuration on VR")
        self.clear_bgp(VR=self.vrs[self.vr_ix_d])
        self.step.genStep("Clear BGP configuration on Appliance")
        self.DisableBGP(self.sps[self.sp_ix_d])
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d], '')
        self.step.genStep("Configure Loopback interface on Appliance %s" % self.sps[self.sp_ix_d]['name'])
        #self.addloopback(sps=[self.sps[self.sp_ix_d]], interface="lo1", ip="<redacted-ip>", mask="32")
        appliancePostBySp(RestURL.LOOPBACK, self.loopback_data, self.sps[self.sp_ix_d])

        self.step.genStep("Enable OSPF on Appliance %s" % self.sps[self.sp_ix_d]['name'])
        appliancePostBySp(RestURL.OSPF_CONFIG_SYSTEM, self.ospf_enable_appliance, self.sps[self.sp_ix_d])

        self.step.genStep("Add OSPF interfaces on Appliance %s" % self.sps[self.sp_ix_d]['name'])
        appliancePostBySp(RestURL.OSPF_CONFIG_INTF, self.ospf_interfaces_config, self.sps[self.sp_ix_d])


        self.step.genStep("Configure BGP on Appliance %s" % self.sps[self.sp_ix_d]['name'])
        self.configbgp(self.sps[self.sp_ix_d], **self.appliance_config)
        # configure bgp neighbour with loopback interface
        self.bgp_config_neigh_appliance['lcl_interface'] = 'lo1'
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_d], **self.bgp_config_neigh_appliance)

        self.step.genStep("Configure BGP on VR %s" % self.vrs[self.vr_ix_d]['name'])
        self.ConfigVR(self.bgp_config_vr, VR=self.vrs[self.vr_ix_d])
        self.ConfigOSPFVR(self.ospf_config_VR, VR=self.vrs[self.vr_ix_d])
        self.show_vr_config(self.vrs[self.vr_ix_d])
        self.spsessions[self.sp_ix_d].execute(("no bgp segment 0 neighbor " + lab_credentials.get('ip_0149') + " single-hop"))
        time.sleep(60)
        assert_true(self.ValidateBGPStatus((lab_credentials.get('ip_0149')), appliance=self.spsessions[self.sp_ix_d], retry=20))

        # set bgp neighbour Admin state to Down
        self.bgp_config_neigh_appliance['enable'] = False
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_d], **self.bgp_config_neigh_appliance)
        time.sleep(30)
        assert_false(self.ValidateBGPStatus((lab_credentials.get('ip_0149')), appliance=self.spsessions[self.sp_ix_d], retry=20))

        # configure bgp neighbour with interface 'any' and admin state UP
        self.bgp_config_neigh_appliance['lcl_interface'] = 'any'
        self.bgp_config_neigh_appliance['enable'] = True
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_d], **self.bgp_config_neigh_appliance)
        self.spsessions[self.sp_ix_d].execute(("no bgp segment 0 neighbor " + lab_credentials.get('ip_0149') + " single-hop"))
        time.sleep(250)
        assert_true(self.ValidateBGPStatus((lab_credentials.get('ip_0149')), appliance=self.spsessions[self.sp_ix_d], retry=20))

    def tearDown(self):
        self.step.genStep("Clear BGP configuration on VR")
        self.clear_bgp(VR=self.vrs[self.vr_ix_d])
        self.step.genStep("Clear BGP configuration on Appliance")
        self.DisableBGP(self.sps[self.sp_ix_d])
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d], '')
