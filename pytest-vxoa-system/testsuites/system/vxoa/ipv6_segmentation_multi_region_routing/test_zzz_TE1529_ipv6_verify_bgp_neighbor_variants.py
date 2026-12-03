from unittest import TestCase

import os, sys
import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.ipv6_segmentation_mrss_routing,
    pytest.mark.test_zzz_TE1529_ipv6_verify_bgp_neighbor_variants
]


class testzzz_TE1529_ipv6_verify_bgp_neighbor_variants(SystemVxoaIpv6SegmentationMrssTemp, TestCase):
    """
    Ipv6 Segmentation MRSS
    Description: Verify IPv6 BGP neighbor endpoint variants between ECVE and VR1 in MRSS topology.
    Supported Version: <redacted-ip>+
    Category/group: routing
    Feature: ipv6 segmentation
    author: shankar

    scenarios:
        1. BGP neighbor variant with ECVE VTI to VR1 physical interface.
        2. BGP neighbor variant with ECVE loopback to VR1 VTI interface.

    steps:
        1. Update route redistribution maps to allow all routes to be redistributed in both directions.
        2. Create IPv6 IPSec tunnel and VTI between ECVE and VR1.
        3. Configure IPv6 BGP between ECVE and VR1 for the requested neighbor variant.
        4. Verify learned route from VR1 is shared to spokes across regions.
        5. Cleanup BGP, loopback, VTI, and IPSec configuration.
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.components = ApMgmGlobals.getTestbed().testbed["components"]
        self.tb_para = ApMgmGlobals.getTestbed().testbed["parameters"]
        self.tg_names = ["SQA-AUTO23-TGA1", "SQA-AUTO23-TGA3", "SQA-AUTO23-TGB1", "SQA-AUTO23-TGC2", "SQA-AUTO23-TGC3",
                         "SQA-AUTO23-TGD1"]
        self.sp_names = ["SQA-AUTO23-ECVA", "SQA-AUTO23-ECVB", "SQA-AUTO23-ECVC", "SQA-AUTO23-ECVD", "SQA-AUTO23-ECVF",
                         "SQA-AUTO23-ECVE"]
        self.vr_names = ["SQA-AUTO23-VR1", "SQA-AUTO23-VR2"]
        self.default_vrf = "Default"
        self.vr_asn = 1000
        self.ec_asn = 10
        self.segments=self.drive_data['all_segments']
        self.vti_name = "vti0"
        self.ipsec_tunnel = "bgp_ipv6_ipsec"
        self.ecve_loopback = (lab_credentials.get('ip6_0809'))
        self.vr1_loopback = (lab_credentials.get('ip6_0774'))
        self.ecve_vti_ip = (lab_credentials.get('ip6_0795'))
        self.vr1_vti_ip = (lab_credentials.get('ip6_0796'))
        self.ecve_lan_ip = (lab_credentials.get('ip6_0728'))
        self.vr1_g1_ip = (lab_credentials.get('ip6_0727'))
        self.appliance_bgp_router_id = self.drive_data["vr2_rtr_id"][0]
        self.current_appliance_bgp_neighbor = None
        self.current_vr_bgp_neighbor = None

        self.bgp_ip = [self.vr1_g1_ip, self.ecve_vti_ip, self.ecve_loopback]
        self.bgp_subnet = self.formatRoutes(self.bgp_ip, ip_version='ipv6')

        self.ecve_lan_v6 = self.tb_para["ECVE-LAN0-V6"]
        self.vr1_g1_v6 = self.tb_para["VR1-GIGABITETHERNET1-V6"]


        self.bgp_data = {"SQA-AUTO23-ECVE": {"rtr_id": self.drive_data["vr1_rtr_id"][0], "asn": "10", "nbr": [
            {"ip": self.tb_para["VR1-GIGABITETHERNET1-V6"], "asn": "1000", "interface": "lan0:1"}]}}

    def test_zzz_TE1529_verify_bgp_neighbor_vti_to_physical(self):
        self.run_bgp_neighbor_variant(vr_neighbour=self.ecve_vti_ip,appliance_neighbor=self.vr1_g1_ip, appliance_interface=self.vti_name,use_loopback=False)


    def test_zzz_TE1529_verify_bgp_neighbor_loopback_to_vti(self):
        self.run_bgp_neighbor_variant(vr_neighbour=self.ecve_loopback,appliance_neighbor=self.vr1_vti_ip, appliance_interface="lo0",use_loopback=False,src="vti")


    def run_bgp_neighbor_variant(self, vr_neighbour="",appliance_neighbor="", appliance_interface="",use_loopback=False,src=""):
        self.vrs[0]["vr_sess"].execute("config terminal\n")
        self.vrs[0]["vr_sess"].execute("interface gigabitEthernet 1")
        self.vrs[0]["vr_sess"].execute(f"no ipv6 address {self.tb_para['VR1-GIGABITETHERNET1-V6']}/64")
        self.vrs[0]["vr_sess"].execute(f"ipv6 address {self.vr1_g1_ip}/64")
        self.vrs[0]["vr_sess"].execute("end\n")
        self.vrs[0]["vr_sess"].execute("write\n")
        output = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[5])
        for rtr, i in enumerate(output["modeIfs"]):
            if i['ifName'] == "lan0":
                for j in i["applianceIPs"]:
                    if j["ip"] == self.tb_para["ECVE-LAN0-V6"]:
                        j["ip"] = self.ecve_lan_ip
                        logger.info("Updating ECVE LAN0 IP to %s for BGP neighbor configuration" % self.ecve_lan_ip)
                        logger.info(j["ip"])
                        logger.info(i)
                        appliancePostBySp(RestURL.DEPLOYMENT, output, self.sps[5])
                        break
        self.createipv6passthroughTunnels(self.ecve_lan_ip,self.vr1_g1_ip)
        self.config_vr1(self.vrs[0]["vr_sess"])
        time.sleep(40)
        self.verifyIpsecTunnelUp(self.spsessions[5], tunnel=self.ipsec_tunnel)
        self.step.genStep("Configure VTI interfaces")

        self.createVTIInterfaceRestAPI(self.sps[5], local_ip=self.ecve_vti_ip, ipsec_tunnel=self.ipsec_tunnel, vti_interface=self.vti_name, interface_type="lan", zone=0)
        
        output=applianceGetBySp("/virtualif/vti", self.sps[5])
        assert_true(self.vti_name in output, "VTI interface is not created on appliance")

        self.createLoopbackInterfaceRestAPI(self.sps[5], local_ip=self.ecve_loopback, loopback_interface="lo0", zone=0)
        output=applianceGetBySp("/virtualif/loopback", self.sps[5])
        assert_true("lo0" in output, "Loopback interface is not created on appliance")

        self.spsessions[5].execute("ping %s -c 5" % self.vr1_vti_ip, timeout=10)
        time.sleep(10)

        self.spsessions[5].execute("show tunnel bgp_ipsec ipsec sas")
        self.vrs[0]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[0]['vr_sess'].execute("sh crypto ipsec sa interface tunnel1")
        self.config_Loopback_VR(self.vrs[0]["vr_sess"], loopback_ip=self.vr1_loopback)
        self.update_default_rtmap(self.sps[5])
        self.config_vr_bgp_neighbor(vr_neighbour,src=src)
        self.configure_appliance_bgp_neighbor(appliance_router_id=self.appliance_bgp_router_id, appliance_neighbor=appliance_neighbor, appliance_interface=appliance_interface)
        self.verify_BGP_Session(local_ip=vr_neighbour, neighbor_ip=appliance_neighbor)

    def config_vr_bgp_neighbor(self, ecve_neighbor_ip,src=""):
        vr = self.vrs[0]
        self.clear_buffer(vr["vr_sess"])
        vr["vr_sess"].execute("config terminal\n")
        self.step.genStep("adding BGP configuration in %s" % vr["name"])
        vr["vr_sess"].execute("router bgp %s\n" % self.vr_asn)
        vr["vr_sess"].execute("neighbor %s remote-as %s\n" % (ecve_neighbor_ip, self.ec_asn))
        vr["vr_sess"].execute("address-family ipv6\n")
        vr["vr_sess"].execute("neighbor %s activate\n" % ecve_neighbor_ip)
        vr["vr_sess"].execute(f"neighbor {ecve_neighbor_ip} ebgp-multihop 10\n")
        vr["vr_sess"].execute("network %s\n" % self.bgp_subnet[1])
        vr["vr_sess"].execute("network %s\n" % self.bgp_subnet[2])
        vr["vr_sess"].execute("exit\n")
        out = vr["vr_sess"].execute("commit\n")
        time.sleep(4)
        if "Commit failed" in out:
            vr["vr_sess"].execute("exit discard\n")
        else:
            vr["vr_sess"].execute("save\n")
            time.sleep(2)
            vr["vr_sess"].execute("exit\n")
        if src=="vti":
            vr["vr_sess"].execute("config terminal\n")
            self.step.genStep("adding BGP configuration in %s" % vr["name"])
            vr["vr_sess"].execute("router bgp %s\n" % self.vr_asn)
            vr["vr_sess"].execute(f"neighbor {ecve_neighbor_ip} ebgp-multihop 10\n")
            vr["vr_sess"].execute(f"neighbor {ecve_neighbor_ip} update-source tunnel100\n")
            vr["vr_sess"].execute(f"end")


    def configure_appliance_bgp_neighbor(self, appliance_router_id, appliance_neighbor, appliance_interface):
        self.step.genStep("Configure bgp on appliance ECVE in vrf %s" % self.default_vrf)
        default_vrf_bgp_config = {"rtr_id": appliance_router_id, "asn": self.ec_asn}
        self.config_bgp_on_sp(self.sps[5], vrfname=self.default_vrf, **default_vrf_bgp_config)

        self.step.genStep("Configure bgp neighbour %s on appliance ECVE" % appliance_neighbor)
        data = {
            'self': appliance_neighbor,
            'as_override': False,
            'bfd_desired': False,
            'directly_connected': False,
            'enable': True,
            'evpn': False,
            'gms_marked': False,
            'hold': 90,
            'ka': 30,
            'lcl_interface': appliance_interface,
            'next_hop_self': False,
            'password': '',
            'remote_as': self.vr_asn,
            'rtmap_inbound': 'default_rtmap_bgp_inbound_br',
            'rtmap_outbound': 'default_rtmap_bgp_outbound_br',
            'store_received_routes': False,
            'type': 'Branch'
        }
        self.config_bgp_neighbor_on_sp(self.sps[5], vrfname=self.default_vrf, data=data)
        time.sleep(60)
        self.step.genStep("Verify bgp neighbor state %s" % appliance_neighbor)
        self.validate_bgp(self.sps[5], appliance_neighbor)


    def verify_BGP_Session(self, local_ip, neighbor_ip):
        self.step.genStep("Check BGP peer state, local IP %s" % local_ip)
        output = ""
        nbr_found = 0
        for i in range(30):
            logging.info("Try %s of 30" % (i + 1))
            output = self.spsessions[5].execute("show bgp neighbors")
            for line in output.split("\n"):
                if local_ip in line and neighbor_ip in line and "Established" in line:
                    nbr_found = 1
                    break
            if nbr_found:
                break
            time.sleep(5)
        assert_true(nbr_found, "Neighbor %s not in Established state" % neighbor_ip)

        # self.step.genStep("Check BGP learned route")
        # num_next_hop = 0
        # for i in range(50):
        #     logging.info("Iteration: %s/50" % (i + 1))
        #     output = self.spsessions[5].execute("show subnet bgp ipv6")
        #     num_next_hop = output.count(neighbor_ip)
        #     if num_next_hop < 3:
        #         time.sleep(5)
        #     else:
        #         break
        # assert_true(num_next_hop >= 3)

    def update_default_rtmap(self, appliance):
        "update route redistribution maps of subnet share and bgp inbound"
        subshare_out_maps = applianceGetBySp(RestURL.ROUTE_REDIST_MAP_SS_OUT, appliance)
        subshare_out_maps["default_rtmap_to_subsh"]["prio"]["65525"]["set"]["action"] = "permit"
        subshare_out_maps["default_rtmap_to_subsh"]["prio"]["65535"]["set"]["action"] = "permit"
        appliancePostBySp(RestURL.ROUTE_REDIST_MAP_SS_OUT, subshare_out_maps, appliance)

        bgp_inbound = applianceGetBySp(RestURL.ROUTE_REDIST_MAP_BGP_IN, appliance)
        bgp_inbound["default_rtmap_bgp_inbound_br"]["prio"]["65535"]["set"]["action"] = "permit"
        bgp_inbound["default_rtmap_bgp_inbound_pe"]["prio"]["65535"]["set"]["action"] = "permit"
        appliancePostBySp(RestURL.ROUTE_REDIST_MAP_BGP_IN, bgp_inbound, appliance)
    

    def verifyIpsecTunnelUp(self, spsession, tunnel="bgp_ipsec"):
        output = ""
        for i in range(30):
            output = spsession.execute("show tunnel %s" % tunnel)
            if "Up - Active" in output:
                break
            else:
                time.sleep(10)
        assert_true("Up - Active" in output, "Ipsec tunnel is not up")

    def createipv6passthroughTunnels(self,src,dst):
        self.deleteTunnel(self.sps[5],self.ipsec_tunnel)
        tunnel = {self.ipsec_tunnel: {"alias": self.ipsec_tunnel, "mode": "ipsec_ip", "source": src,
                    "destination": dst, "peername": "", "admin": "up", "max_bw_auto": True,
                    "max_bw": 0, "nat_mode": "none", "ipsec_enable": True,
                    "ipsec": {"security": {"ah": {"algorithm": "sha256"}, "esp": {"algorithm": "aes256"}},
                            "lifetime": 21600, "lifebytes": 0, "pfs": True, "pfsgroup": "14", "ike_aalg": "sha256",
                            "ike_ealg": "aes256", "ike_version": 2, "dhgroup": "14", "ike_lifetime": 21600,
                            "dpd_delay": 10, "dpd_retry": 3, "id_type": "address", "id_str": "",
                            "exchange_mode": "main", "ike_id_local": "", "ike_id_remote": ""},
                    "ipsec_arc_window": "1024", "presharedkey": lab_credentials.get('ipsec_psk')}}

        appliancePostBySp(RestURL.THIRD_PARTY_TUNNELS_CONFIG, tunnel, self.sps[5])

    
    def get_tunnel_id(self, session, tunnel_name):
        output=applianceGetBySp(RestURL.THIRD_PARTY_TUNNELS_ALIASES+"?limit=5&matchingAlias=%s" % tunnel_name, session)
        return output[0]["id"] if tunnel_name in output and len(output) > 0 else None

    def deleteTunnel(self, session,tunnel_name):
            tunnel_id = self.get_tunnel_id(session,tunnel_name)
            if tunnel_id:
                applianceDeleteBySp(RestURL.THIRD_PARTY_TUNNELS_CONFIG + "/" + tunnel_id, session)
    

    def createVTIInterfaceRestAPI(self, sp, local_ip="", ipsec_tunnel="", vti_interface="", interface_type="wan", zone=0):
        json_data = {vti_interface: {"nmask": 64, "zone": zone, "admin": True, "label": "", "ipaddr": local_ip, "side": interface_type,
                             "tunnel": ipsec_tunnel}}
        appliancePostBySp("/virtualif/vti", json_data, sp)

    def createLoopbackInterfaceRestAPI(self, sp, local_ip="", loopback_interface="", zone=0):
        json_data = {loopback_interface: {"nmask": 128, "zone": zone, "admin": True, "label": "", "ipaddr": local_ip}}
        appliancePostBySp("/virtualif/loopback", json_data, sp)

    def deleteVTIInterfaceCLI(self, spsession, vti_interface=""):
        spsession.execute("no interface %s virtual vti" % vti_interface)
    
    def deleteLoopbackInterface(self, spsession, interface_name=''):
        spsession.execute("no interface %s virtual loopback" % interface_name)
        time.sleep(2)
        self.step.genInfo("Check interface removed.")
        spsession.execute("show interface %s" % interface_name)
    

    def config_Loopback_VR(self, vrsession, loopback_ip=""):
        loopback_cli = ["conf t", "interface Loopback0", f"ipv6 address {loopback_ip}/128", "end"]
        for x in loopback_cli:
            vrsession.execute(x)

    def unconfig_Loopback_VR(self, vrsession):
        loopback_cli = ["conf t", "no interface Loopback0", "end"]
        for x in loopback_cli:
            vrsession.execute(x)
    
    def deleteIpsecTunnelCLI(self, spsession, tunnel_name=""):
        spsession.execute("no interface tunnel %s" % tunnel_name)
        spsession.execute("wr m")
    
    def configBGPVR(self, session, neighbor=None, asn=100, remote_asn=100, via_loopback=True, from_interface="", append=False):
        if not append:
            output = session.execute("show running-config | sec bgp")
            remove_bgp_cmd = ""
            if "router bgp" in output:
                lines = output.splitlines()
                for line in lines:
                    if "router bgp" in line:
                        remove_bgp_cmd = "no %s" % line
                        break

            session.execute("configure terminal")
            if remove_bgp_cmd != "":
                session.execute(remove_bgp_cmd)

        session.execute("configure terminal")
        session.execute("router bgp %d" % asn)
        session.execute("bgp log-neighbor-changes")
        session.execute("redistribute connected")
        #session.execute("redistribute static")
        session.execute("neighbor %s remote-as %d" % (neighbor, remote_asn))
        if asn != remote_asn:
            session.execute("neighbor %s ebgp-multihop 3" % neighbor)
        if via_loopback:
            session.execute("neighbor %s update-source loopback 0" % neighbor)  # use loopback to reach neighbor
        elif via_loopback == False:
            session.execute("no neighbor %s update-source loopback 0" % neighbor)
        elif from_interface != "":
            session.execute("neighbor %s update-source %s" % (neighbor, from_interface))
        session.execute("end")


    def configBGPAppliance(self, session, router_id=(lab_credentials.get('ip_0013')), neighbor=None, asn=0, remote_asn=50, vti_interface="vti0", adjacency="single-hop"):
        session.execute("bgp asn %d" % asn)
        session.execute("bgp neighbor %s remote-as %d branch" % (neighbor, remote_asn))
        if adjacency == "multi-hop":
            session.execute("no bgp neighbor %s single-hop" % neighbor)
        else:
            session.execute("bgp neighbor %s single-hop" % neighbor)
        session.execute("bgp router-id %s" % router_id)
        session.execute("wr m", timeout=50)
        session.execute("bgp enable", timeout=50)


    def unconfigBGPVR(self, session, asn=0):
        """
        no router bgp 20
        """
        session.execute("configure terminal")
        session.execute("no router bgp %d" % asn)
        session.execute("end")

    def unconfigBGPAppliance(self, session, nbr=""):
        session.execute("show bgp neighbors")
        if nbr == "":
            session.execute(("no bgp neighbor " + lab_credentials.get('ip_3036')))
        else:
            session.execute("no bgp neighbor %s" % nbr)

        session.execute("bgp disable", timeout=50)
        session.execute("wr m", timeout=50)

    def config_vr(self, vrsess, cmd_list=""):
        list(map(lambda x: vrsess.execute(x), cmd_list))

    def config_vr1(self, vrsession):
        vr1_config = f"""
conf t
ipv6 unicast-routing
crypto ikev2 proposal PROP-SITE2-new-ipv6 
 encryption aes-cbc-256
 integrity sha256
 group 14
crypto ikev2 policy POL-SITE2-new-ipv6 
 proposal PROP-SITE2-new-ipv6
crypto ikev2 keyring KR-2
 peer pkaliyamoorthy-ecvd
  address {self.ecve_lan_ip}/128
  pre-shared-key {lab_credentials.get('ipsec_psk')}
 !
crypto ikev2 profile SITE2-PROFILE-new-ipv6
 match identity remote address {self.ecve_lan_ip}/128
 authentication local pre-share
 authentication remote pre-share
 keyring local KR-2
crypto ipsec transform-set SITE2-TS-new-ipv6 esp-aes 256 esp-sha256-hmac 
 mode tunnel
crypto ipsec profile ipv6_ipsec_pro
 set security-association lifetime seconds 21600
 set security-association replay window-size 1024 
 set transform-set SITE2-TS-new-ipv6 
 set pfs group14
 set ikev2-profile SITE2-PROFILE-new-ipv6
crypto map ipv6 IPV6-LAB-VPN 10 ipsec-isakmp 
 ! Incomplete
 set peer {self.ecve_lan_ip}
 ! Group  is not an IPv6 group
 set security-association lifetime seconds 21600
 set security-association replay window-size 1024 
 set transform-set SITE2-TS-new-ipv6 
 set pfs group14
 set ikev2-profile SITE2-PROFILE-new-ipv6
end

conf t
ipv6 route {self.ecve_vti_ip}/128 {self.ecve_lan_ip}
ipv6 route {self.ecve_loopback}/128 {self.ecve_lan_ip}
interface Tunnel100
 no ip address
 ipv6 address {self.vr1_vti_ip}/64
 ipv6 enable
 tunnel source {self.vr1_g1_ip}
 tunnel mode ipsec ipv6
 tunnel destination {self.ecve_lan_ip}
 tunnel protection ipsec profile ipv6_ipsec_pro
end
"""
        logging.info("Config being applied on VR1: \n%s" % vr1_config)
        vr1_cmds = ["terminal length 0", "conf t"]
        for line in vr1_config.splitlines():
            vr1_cmds.append(line)
        vr1_cmds.append("end")
        self.config_vr(vrsession, cmd_list=vr1_cmds)


    def unconfig_vr1(self, vrsession):
        vr1_config = f"""
conf t
no ipv6 route {self.ecve_vti_ip}/128 {self.ecve_lan_ip}
no ipv6 route {self.ecve_loopback}/128 {self.ecve_lan_ip}
interface Tunnel100
 no ip address
 no ipv6 address {self.vr1_vti_ip}/64
 no ipv6 enable
 no tunnel source {self.vr1_g1_ip}
 no tunnel mode ipsec ipv6
 no tunnel destination {self.ecve_lan_ip}
 no tunnel protection ipsec profile ipv6_ipsec_pro
 exit
 no interface Tunnel100
end
conf t
no ipv6 unicast-routing
no crypto ikev2 proposal PROP-SITE2-new-ipv6 
 no encryption aes-cbc-256
 no integrity sha256
 no group 14
no crypto ikev2 policy POL-SITE2-new-ipv6 
 no proposal PROP-SITE2-new-ipv6
no crypto ikev2 keyring KR-2
 no peer pkaliyamoorthy-ecvd
  no address {self.ecve_lan_ip}/128
  pre-shared-key {lab_credentials.get('ipsec_psk')}
 !
no crypto ikev2 profile SITE2-PROFILE-new-ipv6
 no match identity remote address {self.ecve_lan_ip}/128
 no authentication local pre-share
 no authentication remote pre-share
 no keyring local KR-2
no crypto ipsec transform-set SITE2-TS-new-ipv6 esp-aes 256 esp-sha256-hmac 
 no mode tunnel
no crypto ipsec profile ipv6_ipsec_pro
 no set security-association lifetime seconds 21600
 no set security-association replay window-size 1024 
 no set transform-set SITE2-TS-new-ipv6 
 no set pfs group14
 no set ikev2-profile SITE2-PROFILE-new-ipv6
no crypto map ipv6 IPV6-LAB-VPN 10 ipsec-isakmp 
 ! Incomplete
 no set peer {self.ecve_lan_ip}
 ! Group  is not an IPv6 group
 no set security-association lifetime seconds 21600
 no set security-association replay window-size 1024 
 no set transform-set SITE2-TS-new-ipv6 
 no set pfs group14
 no set ikev2-profile SITE2-PROFILE-new-ipv6
end


"""
        logging.info("Config being applied on VR1: \n%s" % vr1_config)
        vr1_cmds = ["terminal length 0", "conf t"]
        for line in vr1_config.splitlines():
            vr1_cmds.append(line)
        vr1_cmds.append("end")
        self.config_vr(vrsession, cmd_list=vr1_cmds)

    def tearDown(self):
        self.unconfigBGPAppliance(self.spsessions[5], nbr=self.vr1_g1_ip)
        self.unconfigBGPAppliance(self.spsessions[5], nbr=self.vr1_loopback)
        self.deleteVTIInterfaceCLI(self.spsessions[5], vti_interface=self.vti_name)
        self.deleteLoopbackInterface(self.spsessions[5], interface_name="lo0")
        self.deleteIpsecTunnelCLI(self.spsessions[5], self.ipsec_tunnel)
        output = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[5])
        for rtr, i in enumerate(output["modeIfs"]):
            if i['ifName'] == "lan0":
                for j in i["applianceIPs"]:
                    if j["ip"] == self.ecve_lan_ip:
                        j["ip"] = self.tb_para["ECVE-LAN0-V6"]
                        logger.info("Updating ECVE LAN0 IP to %s for BGP neighbor configuration" % self.ecve_lan_ip)
                        logger.info(j["ip"])
                        logger.info(i)
                        appliancePostBySp(RestURL.DEPLOYMENT, output, self.sps[5])
                        break
        self.unconfigBGPVR(self.vrs[0]['vr_sess'], asn=self.vr_asn)
        self.unconfig_Loopback_VR(self.vrs[0]["vr_sess"])
        self.unconfig_vr1(self.vrs[0]["vr_sess"])
        self.vrs[0]["vr_sess"].execute("config terminal\n")
        self.vrs[0]["vr_sess"].execute("interface gigabitEthernet 1")
        self.vrs[0]["vr_sess"].execute(f"no ipv6 address {self.vr1_g1_ip}/64")
        self.vrs[0]["vr_sess"].execute(f"ipv6 address {self.tb_para['VR1-GIGABITETHERNET1-V6']}/64")
        self.vrs[0]["vr_sess"].execute("end\n")
        self.vrs[0]["vr_sess"].execute("write\n")
        clearAllTgInfos(self.tgs)
        clearAllVRInfo(self.vrs)
        for ses in self.spsessions:
            ses.execute('active-flows reset-all')
            ses.close()