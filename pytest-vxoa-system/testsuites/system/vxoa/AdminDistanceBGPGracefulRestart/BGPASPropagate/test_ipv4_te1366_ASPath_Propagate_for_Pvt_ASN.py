import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from testsuites.system.common.TelnetTools import *
from testsuites.system.common.OSPF_SP_lib import *
from testsuites.system.common.OSPF_VR_lib import *
from testsuites.system.common.system_mega_tun_helpers import *
from testsuites.system.common.system_helpers import *
from testsuites.system.common.Flowlib import *
from conftest import assert_equal
import pdb
import re
import pprint
import time


pytestmark = [
    pytest.mark.asDisableCLIlocal,
    pytest.mark.firstAS,
    pytest.mark.aspathpropagate_common,
    pytest.mark.as_path_propagate,
    pytest.mark.test_ipv4_te1366_ASPath_Propagate_for_Pvt_ASN
]
class Test_ipv4_te1366_ASPath_Propagate_for_Pvt_ASN(SystemVxoaBGPASPropagate, TestCase):
    """
    TE-1366: Issue with AS Path Propagation
    VXOA-75986: Issue description:
    1. BGP AS Path propagation with external peers does not appear to be working in ECOS <redacted-ip>_98790.
       Confirmed working in <redacted-ip>_94809. The EC is rewriting the full AS Path and only setting it’s own AS.
    Topology:
    VR2 <--EBGP---->ECVA <-----EBGP-----------> ECVB(DUT) <---EBGP--> VR15 (need to be verified in VR15)

    Steps to Repro:

    1. Establish BGP sessions according to the topology provided above.
    2. Configure BIO and enable subnet sharing, in the default_rtmap_to_subsh allow BGP
    2. From the ECVB subnet share routes should be learned from VR2 to ECVA with "AS Path Propagate" enabled in the BGP tab.
    3. Now advertise these routes learned from ECVB to VR15.
    4. All routes on VR15 should be learned with all prepended AS numbers.
    VR2 Config:
        bgpreg-vr2#sh run | s r b
        router bgp 65104
         bgp log-neighbor-changes
         no bgp default ipv4-unicast
         neighbor <redacted-ip> remote-as 65105
         !
         address-family ipv4
          network <redacted-ip>
          redistribute connected
          neighbor <redacted-ip> activate
          neighbor <redacted-ip> route-map AS_PATH_1 out
         exit-address-family
        bgpreg-vr2#sh run | i route-map AS_PATH_1
          neighbor <redacted-ip> route-map AS_PATH_1 out
        route-map AS_PATH_1 permit 10
        bgpreg-vr2#sh run | s route-map AS_PATH_1
          neighbor <redacted-ip> route-map AS_PATH_1 out
        route-map AS_PATH_1 permit 10
         set as-path prepend 65530 65511 65475 65201 65202
        bgpreg-vr2#
    VR15 Config:
        bgpreg-vr15#sh run | s r b
        router bgp 64512
         bgp log-neighbor-changes
         neighbor <redacted-ip> remote-as 65110
         !
         address-family ipv4
          neighbor <redacted-ip> activate
         exit-address-family
        bgpreg-vr15#



    author: <redacted>
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.rtmap_aspath = "AS_PATH_1"
        self.prepend_asn = "65530 65511 65475 65201 65202"
        self.pvt_asn = ",".join(self.prepend_asn.split(" "))
        self.step.genInfo(
            " VR2 ebgp SP1. SP1 learns <redacted-ip>/32 from VR2. VR2 has route-map configured to prepend pvt ASNs. "
            "Check SP1 has learned all th ASN's and the same is advertised to SP2 over sdwan-fabric, SP2 has adverstised the same with it's BGP peer VR15.")
        self.step.genStep(" Login VR5, VR15")
        self.vr_names = ["VR2", "VR15"]
        self.vr_asn = ["65104","64512"]
        self.sp_asn = ["65105","65110"]
        self.expected_asn_on_vr = f"{self.sp_asn[1]} {self.vr_asn[0]} {self.prepend_asn}"
        self.expected_subnet=(lab_credentials.get('ip_2367') + "/32")
        self.vr2_intf="lan0"
        self.vr15_intf="lan2"
        #Reverse order sp2 asn, sp1 asn, vr2 asn and pvt asn
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)


    def test_ipv4_te1366_ASPath_Propagate_for_Pvt_ASN(self):
        self.BuildOverlay()
        self.step.genInfo("Configure BGP and route-map on VR2")

        self.config_VR2_SP1Lan0_ebgp()
        self.config_BGP_on_SP(sp=self.sps[0], asn=self.sp_asn[0], remote_asn=self.vr_asn[0],
                              neighIP=self.vra2_g2, rtr_id=self.sp1_lan0,intf=self.vr2_intf)
        self.config_VR15_SP2Lan2_ebgp()
        self.config_BGP_on_SP(sp=self.sps[1], asn=self.sp_asn[1], remote_asn=self.vr_asn[1],
                              neighIP=self.vrb15_g2, rtr_id=self.sp2_lan2,intf=self.vr15_intf)
        self.update_rtmap_subsh(sp=self.sps[0])
        self.update_rtmap_subsh(sp=self.sps[1])
        time.sleep(60)
        self.step.genStep("Verify Routes are advertised from VR2 to SP1")
        self.verify_Routes_learned_On_SP(sp=self.sps[0],expected_subnet=self.expected_subnet,as_path=f"{self.vr_asn[0]},{self.pvt_asn}")
        self.verify_Routes_learned_On_SP(sp=self.sps[1], expected_subnet=self.expected_subnet,
                                         as_path=f"{self.vr_asn[0]},{self.pvt_asn}")
        self.verify_Routes_learned_On_VR(vr=self.vrs[1],expected_subnet=self.expected_subnet,expected_as_path=self.expected_asn_on_vr)




    def config_VR2_SP1Lan0_ebgp(self, config=True):
        self.step.genInfo("Configure BGP and route-map on VR2")
        if config:
            self.step.genInfo(
                "Create a loopback interface on vr2 and add that network in bgp config for it to be verified in vr15")
            self.loopbackintf = ["config t", "interface loopback 1", (" ip address " + lab_credentials.get('ip_2367') + " 255.255.255.255"),
                                 "end"]
            self.rtmapcli = ["config t", "route-map %s permit 10" % self.rtmap_aspath,
                             f"set as-path prepend {self.prepend_asn}", "end"]
            self.vr2cli = ["config t", f"router bgp {self.vr_asn[0]}", "bgp log-neighbor-changes",f"bgp router-id {self.vra2routerid}",
                           ("network " + lab_credentials.get('ip_2367') + " mask 255.255.255.255"),
                           f"neighbor {self.sp1_lan0} remote-as {self.sp_asn[0]}", "address-family ipv4",
                           f"neighbor {self.sp1_lan0} route-map AS_PATH_1 out",
                           "exit","exit"]
        else:
            self.step.genInfo("Unconfigure BGP, Route-Map and delete loopback interface on VR2")
            self.vr2cli = ["config t", f"no router bgp {self.vr_asn[0]}", "exit"]
            self.rtmapcli = ["config t", "no route-map %s permit 10" % self.rtmap_aspath, "end"]
            self.loopbackintf = ["config t", "no interface loopback 1"]

        for x in self.rtmapcli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)
        for x in self.loopbackintf:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

    def config_VR15_SP2Lan2_ebgp(self, config=True):
        if config:
            self.step.genInfo("Configure BGP on VR15")
            self.vr15cli = ["config t", f"router bgp {self.vr_asn[1]}", "bgp log-neighbor-changes","bgp router-id %s" % self.vrb15routerid,
                       f"neighbor {self.sp2_lan2} remote-as {self.sp_asn[1]}",
                       "exit","exit"]
        else:
            self.step.genInfo("Unconfigure BGP on VR15")
            self.vr15cli = ["config t", f"no router bgp {self.vr_asn[1]}", "exit"]

        for x in self.vr15cli:
            self.vrs[1]['vr_sess'].execute(x, timeout=180)

    def config_BGP_on_SP(self,sp,asn,rtr_id,remote_asn='',neighIP='',intf='any',enable=True,admin_status=True,as_path_adv=True,config=True):
        bgp_config = applianceGetBySp(RestURL.BGP_CONFIG, sp)
        if config:
            self.step.genStep("Configure system level BGP on appliance")
            self.step.genInfo("configure neigh as VR2 and VR15")
            bgp_json = {
            "asn": asn,
            "enable": enable,
            "enable_gms_marked": False,
            "graceful_restart_en": False,
            "log_nbr_msgs": True,
            "max_restart_time": 120,
            "remote_as_path_advertise": as_path_adv,
            "route_target": {
                "0" : {
                    "self": 0,
                    "export": "0:0",
                    "import": "0:0"
                }
            },
            "rtr_id": rtr_id,
            "stale_path_time": 150
        }
            bgp_config.update(bgp_json)
        else:
            self.step.genStep("Unconfigure system level BGP on appliance")
            self.step.genInfo("Unconfigure neigh as VR2 and VR15")
            bgp_config = {}
        appliancePostBySp(RestURL.BGP_CONFIG, bgp_config, sp)
        if neighIP != "":
            self.config_BGP_Peer_on_SP(sp=sp,remote_asn=remote_asn,neighIP=neighIP,intf=intf,admin_status=admin_status,config=config)
        self.step.genInfo("BGP config posted successfully")

    def config_BGP_Peer_on_SP(self,sp,remote_asn,neighIP,intf,admin_status=True,config=True):
        bgp_peer_config = applianceGetBySp(RestURL.BGP_CONFIG_NEIGHBOR, sp)
        if config:
            self.step.genStep("Configure BGP Peers on SP")
            peer_config = {
                neighIP: {
                    "self": neighIP,
                    "as_override": False,
                    "bfd_desired": False,
                    "directly_connected": False,
                    "enable": admin_status,
                    "evpn": False,
                    "gms_marked": False,
                    "hold": 90,
                    #"import_rtes": True,
                    #"in_med": 0,
                    "ka": 30,
                    "lcl_interface": intf,
                    "next_hop_self": False,
                    "password": "",
                    "remote_as": remote_asn,
                    "rtmap_inbound": "default_rtmap_bgp_inbound_br",
                    "rtmap_outbound": "default_rtmap_bgp_outbound_br",
                    "store_received_routes": False,
                    "type": "Branch"
                }
            }
        else:
            self.step.genStep("Unconfigure BGP Peers on SP")
            peer_config = {}
        bgp_peer_config.update(peer_config)
        appliancePostBySp(RestURL.BGP_CONFIG_NEIGHBOR,bgp_peer_config, sp)
        self.step.genStep("BGP Peer configuration posted successfully")

    def verify_Routes_learned_On_SP(self,sp,expected_subnet,as_path):
        self.step.genInfo(f"Verify if Route {expected_subnet} learned on SP {sp['name']}")
        routes_learned = applianceGetBySp(RestURL.SUBNETS3_ALL, sp)
        pass_flag = 0
        if routes_learned:
            for i in range(0,len(routes_learned['subnets']['entries'])):
                if str(expected_subnet) in routes_learned['subnets']['entries'][i]['state']['prefix']:
                    self.step.genInfo("Expected Route is learnt verifying as path details")
                    assert_true(routes_learned['subnets']['entries'][i]['state']['learned_bgp'])
                    assert_equal(routes_learned['subnets']['entries'][i]['state']['routeType'], 'EBGP')
                    assert_equal(routes_learned['subnets']['entries'][i]['state']['aspath'], as_path,f"Expected AS Path is not propagated to the SP {sp['name']}")
                    self.step.genStep("AS path is propagated as expected")
                    pass_flag = 1
        assert_true(pass_flag,f"Expected route {expected_subnet} is not learnt")

    def verify_Routes_learned_On_VR(self, vr, expected_subnet, expected_as_path):
        self.step.genInfo(f"Verify if Route {expected_subnet} learned on SP {vr['name']}")
        routes_learned = vr['vr_sess'].execute(f"sh ip bgp | s {expected_subnet}")
        as_path_pattern = re.compile(
                rf"{re.escape(expected_subnet)}.*?\n(?:\s+.*?\n)*?\s+[\d.]+\s+\d+\s+\d+\s+([\d\s]+) i",
                re.DOTALL)
        match = as_path_pattern.search(routes_learned)
        if match:
            actual_as_path = " ".join(match.group(1).split())
            assert_equal(actual_as_path,expected_as_path, f"AS path mismatch! Expected: {expected_as_path}, Actual: {actual_as_path}")
        else:
            self.step.genInfo(f"AS path not found for subnet {expected_subnet}.")

    def update_rtmap_subsh(self,sp,rtmap_name="default_rtmap_to_subsh",src_proto="all",action="permit",prefix="",
                           bgp_community="",match_ospf_tag="",set_ospf_tag="",metric="",subnet_mask="24",comment="",
                           reset=False,prio_offset=None,delete=False):
        self.step.genStep("Configure Route map to subnet share")
        rtmap_json = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, sp)

        # Initialize rtmap_json if rtmap_name is not present
        if rtmap_name not in rtmap_json:
            self.step.genStep(f"Create new routemap {rtmap_name}")
            rtmap_json[rtmap_name] = {
                "map_type": "subshare-out",
                "prio": {}
            }

        prio = rtmap_json[rtmap_name]['prio']
        rule_found = False

        if prio_offset is None:
            # Overwrite existing rules
            for rtmap_prio, rtmap in sorted(prio.items(), key=lambda x: int(x[0])):
                if src_proto == "all" or rtmap['match']['src_proto'] == src_proto:
                    rule_found = True
                    if reset:
                        # Delete duplicate rules with higher priority for the same src_proto
                        higher_priority_rules = [int(p) for p, details in prio.items() if
                                                 details['match']['src_proto'] == rtmap['match']['src_proto'] and int(
                                                     p) > int(rtmap_prio)]
                        for p in higher_priority_rules:
                            del prio[str(p)]
                        rtmap['match'] = {"src_proto": rtmap['match']['src_proto']}
                        rtmap['set'] = {"action": "permit"}
                    else:
                        # Update existing rule
                        if rtmap['match']['src_proto'].lower() == "ospf" and match_ospf_tag:
                            rtmap['match']['ospf_tag'] = match_ospf_tag
                            rtmap['set']['ospf_tag'] = set_ospf_tag
                        elif rtmap['match']['src_proto'].lower() == "bgp" and bgp_community:
                            rtmap['match']['comm_flt'] = bgp_community
                        if prefix:
                            prefix_subnet = str(self.get_network_address(prefix, subnet_mask)) + '/24'
                            rtmap['match']['prefix'] = prefix_subnet
                        rtmap['set']['action'] = action
                        if metric:
                            rtmap['set']['metric'] = metric
                        else:
                            rtmap['set'].pop('metric', None)

                    if src_proto != "all":
                        break  # Exit loop after updating the first occurrence

        # Add new entry only if prio_offset is given or no rule is found
        if prio_offset is not None or not rule_found:
            # Determine new priority number for adding a new rule
            existing_prios = {int(prio_num) for prio_num, details in prio.items() if
                              src_proto == "all" or details['match']['src_proto'] == src_proto}
            base_prio = max(existing_prios, default=100) + 10
            new_prio_num = str(base_prio + prio_offset if prio_offset else base_prio)

            # Add or update the rule with the specified action
            prio[new_prio_num] = {
                "enabled": True,
                "gms_marked": False,
                "match": {"src_proto": src_proto}
            }
            if prefix and src_proto != "local":
                prefix_subnet = str(self.get_network_address(prefix, subnet_mask)) + '/24'
                prio[new_prio_num]['match']['prefix'] = prefix_subnet
            prio[new_prio_num]['set'] = {"action": action}
            if metric:
                prio[new_prio_num]['set']['metric'] = metric

        # Ensure there's a rule for `src_proto = "local"`
        if "local" not in [rtmap['match']['src_proto'] for rtmap in prio.values()]:
            next_prio_num_local = str(max(int(k) for k in prio.keys()) + 10)
            prio[next_prio_num_local] = {
                "enabled": True,
                "gms_marked": False,
                "match": {"src_proto": "local"},
                "set": {"action": "permit"}
            }

        # Update rtmap_json with the modified prio
        rtmap_json[rtmap_name]['prio'] = prio
        if delete:
            rtmap_json.pop(rtmap_name)
        # Post the updated rtmap_json
        response = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, rtmap_json, sp)

        self.step.genInfo(response)

    def tearDown(self):
        self.step.genStep("Teardown Started")
        self.delete_Overlay()
        self.config_VR2_SP1Lan0_ebgp(config=False)
        self.config_BGP_on_SP(sp=self.sps[0], asn=self.sp_asn[0], remote_asn=self.vr_asn[0],
                              neighIP=self.vra2_g2, rtr_id=self.sp1_lan0, intf=self.vr2_intf,config=False)
        self.config_VR15_SP2Lan2_ebgp(config=False)
        self.config_BGP_on_SP(sp=self.sps[1], asn=self.sp_asn[1], remote_asn=self.vr_asn[1],
                              neighIP=self.vrb15_g2, rtr_id=self.sp2_lan2, intf=self.vr15_intf,config=False)
        self.step.genInfo("Teardown completed")



