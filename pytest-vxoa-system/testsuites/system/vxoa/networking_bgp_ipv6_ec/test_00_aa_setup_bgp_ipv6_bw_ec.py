import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_bgp_ipv6_bw_ec_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_ipv6_ec,
    pytest.mark.test_00_aa_setup_bgp_ipv6_bw_ec
]
class Test_00_aa_setup_bgp_ipv6_bw_ec(system_vxoa_bgp_ipv6_bw_ec_temp, TestCase):
    """
    Setup testcase for BGP IPv6 between ECs.

    Steps:
    1. Create labels and apply.
    2. Remove the BIOs config if present
    3. Configure IPv6 address on the lan1 interfaces of ECVA1(<redacted-ip>/64) & ECVA2(<redacted-ip>/64)

    Testbed: FWZSelfGenRegressionTestBed
    CFD/NFR: TE-1255
    Category/group: Routing
    Feature: BGP IPv6- Bw ECVs
    author: sselvarajan
    """
    def init(self):
        self.vr_names = self.drive_data['vrs']
        self.vrs = createSpecificVRInfo(self.vr_names)

    def test_00_aa_setup_bgp_ipv6_bw_ec(self):
        labels_data = {"wan": {"1": {"name": "MPLS1", "active": True, "topology": 0},
                               "2": {"name": "INET1", "active": True, "topology": 0},
                               "3": {"name": "LTE", "active": True, "topology": 2},
                               "6": {"name": "INET2", "active": True, "topology": 0},
                               "7": {"name": "MPLS2", "active": True, "topology": 0}},
                       "lan": {"4": {"name": "Voice", "active": True, "topology": 0},
                               "5": {"name": "Data", "active": True, "topology": 0}}}
        self.removeBIO()
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, labels_data)
        self.enableSubnetSharing_vrf(self.sps)
        self.update_deployment_profile_vrf(self.ecva1, interfaces=self.drive_data['ecva1_interfaces'],
                                           labels=self.drive_data['ecva1_labels'])
        self.update_deployment_profile_vrf(self.ecva2, interfaces=self.drive_data['ecva2_interfaces'],
                                           labels=self.drive_data['ecva2_labels'])
        deployment_data = applianceGetBySp(RestURL.DEPLOYMENT, self.ecva1)
        deployment_data2 = applianceGetBySp(RestURL.DEPLOYMENT, self.ecva2)
        sp1_interfaces = []
        sp2_interfaces = []
        for i, intfc in enumerate(deployment_data['modeIfs']):
            sp1_interfaces.append(intfc['ifName'])
        for i, intfc in enumerate(deployment_data2['modeIfs']):
            sp2_interfaces.append(intfc['ifName'])
        self.step.genStep("Update lan1 IP with IPv6 IP on %s deployment" % self.ecva1['name'])
        if self.sp1_local_interface not in sp1_interfaces:
            sp1_data = {'devNum': 'rtr4', 'ifName': 'lan1',
                        'applianceIPs': [{'ip': self.drive_data['ecva1_lan1_ipv6'][0].split("/")[0],
                                          'mask': self.drive_data['ecva1_lan1_ipv6'][0].split("/")[1],
                                          'wanNexthop': self.drive_data['ecva2_lan1_ipv6'][0].split("/")[0],
                                          'dhcp': False, 'lanSide': True, 'wanSide': False,
                                          'label': '', 'harden': 0, 'behindNAT': 'none', 'maxBW': {}, 'zone': 0,
                                          'comment': '', 'vrf': 0, 'proxy_arp': False}]}
            deployment_data['modeIfs'].append(sp1_data)
            appliancePostBySp(RestURL.DEPLOYMENT, deployment_data, self.ecva1)
        else:
            deployment_data['modeIfs'][i]['applianceIPs'][0]['ip'] = self.drive_data['ecva1_lan1_ipv6'][0].split("/")[0]
            deployment_data['modeIfs'][i]['applianceIPs'][0]['mask'] =\
                self.drive_data['ecva1_lan1_ipv6'][0].split("/")[1]
            deployment_data['modeIfs'][i]['applianceIPs'][0]['wanNexthop'] =\
                self.drive_data['ecva2_lan1_ipv6'][0].split("/")[0]
            appliancePostBySp(RestURL.DEPLOYMENT, deployment_data, self.ecva1)
        self.step.genStep("Update lan1 IP with IPv6 IP on %s deployment" % self.ecva2['name'])
        if self.sp2_local_interface not in sp2_interfaces:
            sp2_data = {'devNum': 'rtr4', 'ifName': 'lan1',
                        'applianceIPs': [{'ip': self.drive_data['ecva2_lan1_ipv6'][0].split("/")[0],
                                          'mask': self.drive_data['ecva2_lan1_ipv6'][0].split("/")[1],
                                          'wanNexthop': self.drive_data['ecva1_lan1_ipv6'][0].split("/")[0],
                                          'dhcp': False, 'lanSide': True, 'wanSide': False,
                                          'label': '', 'harden': 0, 'behindNAT': 'none', 'maxBW': {}, 'zone': 0,
                                          'comment': '', 'vrf': 0, 'proxy_arp': False}]}
            deployment_data2['modeIfs'].append(sp2_data)
            appliancePostBySp(RestURL.DEPLOYMENT, deployment_data2, self.ecva2)
        else:
            deployment_data2['modeIfs'][i]['applianceIPs'][0]['ip'] =\
                self.drive_data['ecva2_lan1_ipv6'][0].split("/")[0]
            deployment_data2['modeIfs'][i]['applianceIPs'][0]['mask'] = \
                self.drive_data['ecva2_lan1_ipv6'][0].split("/")[1]
            deployment_data2['modeIfs'][i]['applianceIPs'][0]['wanNexthop'] = \
                self.drive_data['ecva1_lan1_ipv6'][0].split("/")[0]
            appliancePostBySp(RestURL.DEPLOYMENT, deployment_data2, self.ecva2)

    def tearDown(self):
        try:
            self.step.genStep('Close Appliance sessions')
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
            self.step.genStep("Close VR sessions.")
            clearAllVRInfo(self.vrs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

