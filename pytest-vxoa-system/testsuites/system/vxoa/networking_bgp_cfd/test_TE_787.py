import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import ipaddress


pytestmark = [
    pytest.mark.test_TE_787,
    pytest.mark.bgp_cfd_nonvrf
]
class testTE787(SystemVxoaBGPCFD, TestCase):
    '''
    VXOA-60370: TE-787 VXOA-57839 BGP routes are not sent to neighbor when route maps exceeds 128 character
    author: rbaranwal
    Steps:
    1.	Configure ebgp between ecva and VR2 on the connected interface with default inbound and outbound route map.
    2.	Configure ebgp session between ecva and VR1 on the connected interface with default inbound and outbound route map.
    3.	Verify that ebgp is up between ecva and VR1 and ebgp is up between ecva and VR24.
    4.  Configure 30 lo's on VR2 and bring it up5.
    5.  Redistribute these 30 loopback ip's  under bgp on VR26.
    6.  Verify that routes are learnt on ecva using sh bgp route-table from VR27.
    7.  Verify that these routes are installed in rtm rib table using sh rtm rib output on ecva.
    8.  Verify that all these 30 ip prefixes are advertised to VR1 also using sh bgp segment 0 <neigh ip> advertised-routes output
    9.  Now click on edit for bgp neighbor connecting to VR1, go to outbound route map, create a new route map say XYZ and permit only first 20 IP prefixes in the rule with source protocol as bgp.
    10. Apply the rule and apply the changes and save it.
    11. Clear bgp neigbhor between VR1 and ecva.
    12. Check the ebgp neighbor is established again between VR1 and ecva.
    13. Check the 20 Ip prefixes are advertised to VR1 using sh bgp segment 0 <neig ip> advertised-routes on ecva
    14. Check the 20 Ip prefixes using sh ip bgp on VR2
    '''
    def init(self):
        self.bgp_default=self.drive_data['Bgp_default']
        self.sp_ix_d=int(self.bgp_default[0])
        self.vr_ix_d=int(self.bgp_default[1])
        self.bgp_config_default={'asn':'100','rtr_id':(lab_credentials.get('ip_1679'))}
        self.bgp_config_default_neigh1={"remote_as": 200,'n_ip' : self.tb_params[self.bgp_default[3]]}
        self.bgp_config_default_neigh2 = {"remote_as": 300, 'n_ip': self.tb_params['VR4-G1']}
        self.outbound_map = 'XYZ'
        self.bgp_config_default_neigh2_updated = {"remote_as": 300, 'n_ip': self.tb_params['VR4-G1'], 'rtmap_outbound': self.outbound_map}
        self.bgp_config_default_vr=['router bgp 200', ' bgp log-neighbor-changes', 'redistribute connected', 'redistribute static', ' neighbor {} remote-as 100'.format(self.tb_params[self.bgp_default[2]]), 'exit', 'exit']
        self.bgp_config_default_vr_2 = ['router bgp 300', ' bgp log-neighbor-changes', 'redistribute connected',
                                      'redistribute static',
                                      ' neighbor {} remote-as 100'.format(self.tb_params['ecva-wan3']), 'exit',
                                      'exit']
        self.loopback_interface=['Loopback0', 'Loopback1', 'Loopback2', 'Loopback3', 'Loopback4',
                                 'Loopback5', 'Loopback6', 'Loopback7', 'Loopback8', 'Loopback9',
                                 'Loopback10', 'Loopback11', 'Loopback12', 'Loopback13', 'Loopback14',
                                 'Loopback15', 'Loopback16', 'Loopback17', 'Loopback18', 'Loopback19',
                                 'Loopback20', 'Loopback21', 'Loopback22', 'Loopback23', 'Loopback24',
                                 'Loopback25', 'Loopback26', 'Loopback27', 'Loopback28', 'Loopback29'
                                 ]
        self.loopback_ip=[(lab_credentials.get('ip_2734')), (lab_credentials.get('ip_2736')), (lab_credentials.get('ip_2738')), (lab_credentials.get('ip_2740')), (lab_credentials.get('ip_2742')),
                          (lab_credentials.get('ip_2744')), (lab_credentials.get('ip_2746')), (lab_credentials.get('ip_2748')), (lab_credentials.get('ip_2750')), (lab_credentials.get('ip_2752')),
                          (lab_credentials.get('ip_2754')), (lab_credentials.get('ip_2756')), (lab_credentials.get('ip_2758')), (lab_credentials.get('ip_2760')), (lab_credentials.get('ip_2762')),
                          (lab_credentials.get('ip_2764')), (lab_credentials.get('ip_2766')), (lab_credentials.get('ip_2768')), (lab_credentials.get('ip_2770')), (lab_credentials.get('ip_2772')),
                          (lab_credentials.get('ip_2773')), (lab_credentials.get('ip_2774')), (lab_credentials.get('ip_2775')), (lab_credentials.get('ip_2776')), (lab_credentials.get('ip_2777')),
                          (lab_credentials.get('ip_2778')), (lab_credentials.get('ip_2779')), (lab_credentials.get('ip_2780')), (lab_credentials.get('ip_2781')), (lab_credentials.get('ip_2782'))
                          ]

        self.bgp_new_map = {
            self.outbound_map: {
                "map_type": "bgp-outbound",
                "prio": {
                    "10": {
                        "set": {
                            "action": "permit"
                        },
                        "match": {
                            "prefix": "<redacted-ip>/24|<redacted-ip>/24|<redacted-ip>/24|<redacted-ip>/24|"
                                      "<redacted-ip>/24|<redacted-ip>/24|<redacted-ip>/24|<redacted-ip>/24|"
                                      "<redacted-ip>/24|<redacted-ip>/24|<redacted-ip>/24|<redacted-ip>/24|"
                                      "<redacted-ip>/24|<redacted-ip>/24|<redacted-ip>/24|<redacted-ip>/24|"
                                      (lab_credentials.get('ip_2765') + "/24|" + lab_credentials.get('ip_2767') + "/24|" + lab_credentials.get('ip_2769') + "/24|" + lab_credentials.get('ip_2771') + "/24"),
                            "comm_flt": "",
                            "src_proto": "bgp"
                        },
                        "gms_marked": False,
                        "enabled": True
                    }
                }
            }
        }

    def test_TE_787(self):
        self.step.genStep("Clear BGP configuration on VR")
        self.clear_bgp(VR=self.vrs[self.vr_ix_d])
        self.step.genStep("Clear BGP configuration on Appliance")
        self.DisableBGP(self.sps[self.sp_ix_d])
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'')

        self.step.genStep("Configure BGP on Appliance and VR1")
        self.configbgp(self.sps[self.sp_ix_d], **self.bgp_config_default)
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_d], **self.bgp_config_default_neigh1)
        self.ConfigVR(self.bgp_config_default_vr, VR=self.vrs[self.vr_ix_d])

        self.step.genStep("Configure BGP on Appliance and VR4")
        self.ConfigVR(self.bgp_config_default_vr_2, VR=self.vrs[4])
        self.configbgp(self.sps[self.sp_ix_d], **self.bgp_config_default)
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_d], **self.bgp_config_default_neigh2)

        self.step.genStep("Configure loopback interfaces on VR")
        for interface,ip in zip(self.loopback_interface,self.loopback_ip):
            cmd=['interface {}'.format(interface), ('ip address {} 255.255.255.0').format(ip), 'no shutdown', 'end']
            self.ConfigVR(cmd,VR=self.vrs[self.vr_ix_d])
        time.sleep(60)
        self.prefixes = []
        for ip in self.loopback_ip:
            route = '.'.join(ip.split('.')[:3]) + '.0/24'
            self.prefixes.append(route)
            assert_true(self.verify_routes(self.sps[self.sp_ix_d], route, **{'state': 'UP', 'learnedFromIp':self.tb_params[self.bgp_default[3]]}))
        self.step.genStep("Verify routes present in sh rtm rib output")
        self.verify_rtm_rib(self.spsessions[self.sp_ix_d], self.prefixes, nexthop=self.tb_params[self.bgp_default[3]])
        self.verify_route_adverised_to_neighbor(self.spsessions[self.sp_ix_d], self.tb_params['VR4-G1'], self.prefixes)

        self.step.genStep("Delete BGP neighbor VR4")
        url = '/bgp/config/neighbor/{}'.format(self.tb_params['VR4-G1'])
        o = applianceRestDeleteBySp(url, self.sps[0])
        self.step.genStep("{}".format(o))

        time.sleep(60)
        self.step.genStep("Add bgp outbound route map with only first 20 prefixes allowed")
        self.add_bgp_out_map()
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_d], **self.bgp_config_default_neigh2_updated)
        time.sleep(60)

        self.step.genStep("Verify BGP established")
        assert_true(self.ValidateBGPStatus(self.tb_params['VR4-G1'], appliance=self.spsessions[self.sp_ix_d], retry=20))

        self.step.genStep("Verify allowed prefixes are advertised as expected")
        self.verify_route_adverised_to_neighbor(self.spsessions[self.sp_ix_d], self.tb_params['VR4-G1'], self.prefixes[:20])
        self.step.genStep("Verify prefixes which are not allowed are not advertised")
        cmd = 'show bgp segment 0 neighbor %s advertised-routes' % self.tb_params['VR4-G1']
        output = self.spsessions[0].execute(cmd)
        for prefix in self.prefixes[20:]:
            flag = False
            for line in output.split("\n"):
                if prefix in line:
                    flag = True
                    break
            assert_false(flag, "%s route advertised to neighbor %s even though not allowed in outbound route map" % (prefix, self.tb_params['VR4-G1']))
        self.step.genStep("Verify routes on VR")
        for route in self.prefixes[:20]:
            assert_true(self.verify_VR_routes(self.vrs[4], route, retry=1), "route %s not present on VR4" % route)
        for route in self.prefixes[20:]:
            assert_false(self.verify_VR_routes(self.vrs[4], route, retry=1), "route %s present on VR4" % route)

    def add_bgp_out_map(self, sp=None):
        if sp is None:
            sp = self.sps[0]
        bgp_out_maps_orig = applianceGetBySp(RestURL.ROUTE_REDIST_MAP_BGP_OUT, sp)
        for key in self.bgp_new_map:
            bgp_out_maps_orig[key] = self.bgp_new_map[key]
        appliancePostBySp(RestURL.ROUTE_REDIST_MAP_BGP_OUT, bgp_out_maps_orig, sp)

    def after(self):
        self.step.genStep("Clear configuration")
        self.step.genStep("un Configure loopback interface on VR")
        for interface in self.loopback_interface:
            cmd=['no interface {}'.format(interface), 'end']
            self.ConfigVR(cmd,VR=self.vrs[self.vr_ix_d])
        self.clear_bgp(VR=self.vrs[self.vr_ix_d])
        self.clear_bgp(VR=self.vrs[4])
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'')
        self.DisableBGP(self.sps[self.sp_ix_d])
