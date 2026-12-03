import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
from api.common.vrcli import *


import re

class SystemVxoaVRFVTITemp(SystemVxoaVRFTemp,FlowsHelpers):
    """
        This is a VRF template for sanity VRF VTI testcases

        author: Nithya Veluswamy
        """

    def init(self):
        pass

    def setUp(self):

        self.vrf_init()
        self.sps = ApMgmGlobals.getallAppliance()

        self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.vr_names = self.drive_data['vr_names']
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
            self.step.genInfo("self.vrs %s" % self.vrs)

        self.VR1_G1 = self.tb_params["VR1-G1"]
        self.VR1_G2 = self.tb_params["VR1-G2"]
        self.VR2_G1 = self.tb_params["VR2-G1"]
        self.VR2_G2 = self.tb_params["VR2-G2"]
        self.VR3_G1 = self.tb_params["VR3-G1"]
        self.VR3_G2 = self.tb_params["VR3-G2"]
        self.VR4_G1 = self.tb_params["VR4-G1"]
        self.VR4_G2 = self.tb_params["VR4-G2"]
        self.VR5_G1 = self.tb_params["VR5-G1"]
        self.VR5_G2 = self.tb_params["VR5-G2"]
        self.VR6_G1 = self.tb_params["VR6-G1"]
        self.VR6_G2 = self.tb_params["VR6-G2"]
        self.ecvb_lan3 = self.tb_params["ecvb-lan3"]
        self.ecvb_lan2 = self.tb_params["ecvb-lan2"]
        self.ecva_wan2 = self.tb_params["ecva-wan2"]
        self.ecva_wan3 = self.tb_params["ecva-wan3"]

        self.Non_Def_vrf_names = self.drive_data["Non_default_vrf_names"]
        self.vti_subnet =self.drive_data["vti_subnet"]
        self.appliances=self.drive_data["appliances"]
        self.ipsec_password=self.drive_data["ipsec_password"][0]
        self.vti_ip_appliance = self.drive_data["vti_ip_appliance"]
        self.vti_ip_vr = self.drive_data["vti_ip_vr"]
        self.bgp_router_id = self.drive_data["bgp_router_id"]
        self.tg_ip = self.drive_data["tg_ip"]
        self.bgp_asn_no = self.drive_data["bgp_asn_no"]
        self.vti_ip_nw = self.drive_data["vti_ip_nw"]
        self.vti_interface= self.drive_data["vti_interface"]


        self.traffic_src1 = self.drive_data['traffic_src'][0]
        self.traffic_src2 = self.drive_data['traffic_src'][1]
        self.traffic_src3 = self.drive_data['traffic_src'][2]
        self.traffic_dst1 = self.drive_data['traffic_dst'][0]
        self.traffic_dst2 = self.drive_data['traffic_dst'][1]
        self.traffic_dst3 = self.drive_data['traffic_dst'][2]

        self.tgs_name = [self.traffic_src1, self.traffic_src2, self.traffic_src3, self.traffic_dst1, self.traffic_dst2,self.traffic_dst3]
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.traffic_src_sess = []
        self.traffic_dst_sess = []
        self.src_sess1 = self.tgs[0]['tgsess']
        self.traffic_src_sess.append(self.src_sess1)
        self.src_ip1 = self.tgs[0]['datapath_ip']
        self.src_sess2 = self.tgs[1]['tgsess']
        self.traffic_src_sess.append(self.src_sess2)
        self.src_ip2 = self.tgs[1]['datapath_ip']
        self.src_sess3 = self.tgs[2]['tgsess']
        self.traffic_src_sess.append(self.src_sess3)
        self.src_ip3 = self.tgs[2]['datapath_ip']
        self.dst_sess1 = self.tgs[3]['tgsess']
        self.traffic_src_sess.append(self.dst_sess1)
        self.dst_ip1 = self.tgs[3]['datapath_ip']
        self.dst_sess2 = self.tgs[4]['tgsess']
        self.traffic_src_sess.append(self.dst_sess2)
        self.dst_ip2 = self.tgs[4]['datapath_ip']
        self.dst_sess3 = self.tgs[5]['tgsess']
        self.traffic_src_sess.append(self.dst_sess3)
        self.dst_ip3 = self.tgs[5]['datapath_ip']
        self.beyond9600 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0444')))
        self.init()
        # Testcase specific init will override this
        self.step.genInfo("Completed Initial setup")


    def configVR(self, vrsess, cmd_list=""):
        self.step.genInfo("Configuring VR")
        list(map(lambda x: vrsess.execute(x), cmd_list))

    def configVRDisablePaging(self, vrsess):
        self.step.genInfo("Disabling paging on VR")
        vrsess.execute("end")
        vrsess.execute("terminal length 0")
        vrsess.execute("wr mem")

    def configCryptoVR(self,vr_session,local_ip,remote_ip,key,isakmp_profile,):

        cmd_list =['conf t',
                'crypto isakmp policy 1',
                "encr aes",
                "authentication pre-share",
                "group 2",
                "lifetime 21600",
                "crypto isakmp key "+key+" address "+remote_ip,
                "crypto isakmp keepalive 10 10 periodic",
                "crypto isakmp profile "+isakmp_profile,
                "keyring default",
                "self-identity address",
                "match identity address "+remote_ip+(" 255.255.255.255"),
                "crypto ipsec transform-set strong esp-aes esp-md5-hmac",
                "mode tunnel",
                "crypto ipsec transform-set strong1 esp-aes esp-sha-hmac",
                "mode tunnel",
                "crypto ipsec profile VTI",
                "set security-association lifetime seconds 21600",
                "set transform-set strong strong1",
                "set isakmp-profile "+isakmp_profile,
                "responder-only",
                "end"]
        self.configVR(vr_session,cmd_list=cmd_list)

    def configIpsecTunnelVR(self,vr_session,tunnel_name,tunnel_ip,local_ip,remote_ip):
        cmd_list1 = ["conf t",
                     "no interface "+tunnel_name]
        self.configVR(vr_session, cmd_list1)

        time.sleep(3)

        cmd_list = ["conf t",
                     "no interface "+tunnel_name,
                     "interface "+tunnel_name,
                     "ip address "+tunnel_ip+ (" 255.255.255.0"),
                     "tunnel source "+local_ip,
                     "tunnel mode ipsec ipv4",
                     "tunnel destination "+remote_ip,
                     "tunnel protection ipsec profile VTI",
                     "end"]
        self.configVR(vr_session,cmd_list)


    def verifyIpsecTunnelUp(self, spsession, tunnel="bgp_ipsec"):
        output = ""
        for i in range(30):
            output = spsession.execute("show tunnel %s" % tunnel)
            if "Up - Active" in output:
                break
            else:
                time.sleep(10)
        assert_true("Up - Active" in output, "Ipsec tunnel is not up")

    def configGRETunnels(self,sp,tunnel_name,tunnel_number,s_ip,d_ip,local_vrf=0):

        # Create tunnels
        self.step.genStep("Config GRE Tunnel")
        tunnel_number = "ptTunnelUi_"+str(tunnel_number)

        #post_data={}

        post_data={tunnel_number:{"alias":tunnel_name,"mode":"gre_ip","source":s_ip,\
                    "local_vrf":local_vrf,"destination":d_ip,"peername":"","admin":"up",\
                    "max_bw_auto":True,"max_bw":0,"nat_mode":"none","ipsec_enable":False,"presharedkey":""}}

        appliancePostBySp(RestURL.THIRD_PARTY_TUNNELS_CONFIG,post_data,sp)

    def configGRETunnelsVR(self,vr_session,tunnel_name,tunnel_ip,local_ip,remote_ip):
        cmd_list1 = ["conf t",
                     "no interface "+tunnel_name]
        self.configVR(vr_session, cmd_list1)

        time.sleep(3)

        cmd_list = ["conf t",
                    "no interface " + tunnel_name,
                    "interface "+tunnel_name,
                    "ip address "+tunnel_ip+ (" 255.255.255.0"),
                    "tunnel source "+local_ip,
                    "tunnel destination "+remote_ip,
                    "end"]
        self.configVR(vr_session,cmd_list)

    def verifyGRETunnelUp(self, spsession, tunnel="GRE"):
        output = ""
        for i in range(30):
            output = spsession.execute("show tunnel %s" % tunnel)
            if "Up - Active" in output:
                break
            else:
                time.sleep(10)
        assert_true("Up - Active" in output, "GRE tunnel is not up")


    def verifyVTIInterface(self, spsession, vti_interface="", ip_address=""):
        actual_got = 0
        for i in range(5):
            output = spsession.execute("sh interfaces %s" % vti_interface)
            lines = output.splitlines()
            actual_got = 0
            for line in lines:
                if ('ip address' in line.lower() or 'ipv4 address' in line.lower()) and ip_address in line.lower():
                    actual_got = actual_got + 1
                if 'link up' in line.lower() and "yes" in line.lower():
                    actual_got = actual_got + 1
            if actual_got == 2:
                break
            else:
                time.sleep(3)
        assert_true(actual_got == 2)

    def reboot_appliance(self,sp):

        post_data = {'reboot_type': 'Normal', 'save_db': True, 'clear_nm': False, 'next_partition': '',
                     'empty_db': False, 'empty_db_err': False, 'delay': 0}

        logger.info("Reboot %s", RestURL.REBOOT)

        appliancePostBySp(RestURL.REBOOT, post_data, sp)

        time.sleep(120)

        details = applianceGetBySp(RestURL.REBOOT, sp)

        logger.info('details %s', details)

    # def ConfigBGPNeighbour(self, appliance, vrfname='Default', **data):
    #         vrf_id = self.get_segment_id(vrfname)
    #         url= '/bgp/config/vrfs/{}/neighbor'.format(vrf_id)
    #         o=applianceGetBySp(url,appliance)
    #         self.step.genStep("Current BGP neighbour configuration:\n{}".format(o))
    #         x={'enable': 'true', 'rtmap_inbound': 'default_rtmap_bgp_inbound_br', 'import_rtes': 'true',
    #            'export_map': 4294967295, 'next_hop_self': 'false', 'password': '', 'gms_marked': 'false', 'ka': 30,
    #            'hold': 90, 'in_med': 0, 'lcl_interface': 'any', 'self': '<redacted-ip>',
    #            'rtmap_outbound': 'default_rtmap_bgp_outbound_br', 'remote_as': 100, 'type': 'Branch'}
    #         if data != {}:
    #             if data.get('n_ip')!=None:
    #                 x.update(data)
    #                 x.update({'self' : x['n_ip']})
    #                 del x['n_ip']
    #             else:
    #                 x.update(data)
    #         d={}
    #         d[x['self']]=x
    #         d.update(o)
    #         #logging.info("BGP neighbour configuration to be configured:\n{}".format(d))
    #         url='bgp/config/vrfs/{}/neighbor'.format(vrf_id)
    #         o=appliancePostBySp(url,d,appliance)
    #         self.step.genStep("{}".format(o))
    #         return True

    def ConfigBGPNeighbour(self, appliance, vrfname='Default', **data):
            #vrf_id = self.get_segment_id(vrfname)
            segments = self.get_segments()
            for segment in segments:
                logging.info(segment)
                if segment["name"] == vrfname:
                    vrf_id = segment["id"]
                    break
            url= '/bgp/config/vrfs/{}/neighbor'.format(vrf_id)
            o=applianceGetBySp(url,appliance)
            self.step.genStep("Current BGP neighbour configuration:\n{}".format(o))
            if self.beyond9600:
                x = {"bfd_desired": False,
                    "enable": True,
                    "evpn": False,
                    "gms_marked": True,
                    "hold": 90,
                    "ka": 30,
                    "lcl_interface": "vti11",
                    "next_hop_self": True,
                    "as_override": True,
                    "store_received_routes": True,
                    "password": "",
                    "remote_as": 100,
                    "rtmap_inbound": "default_rtmap_bgp_inbound_br",
                    "rtmap_outbound": "default_rtmap_bgp_outbound_br",
                    "self": (lab_credentials.get('ip_3042')),
                    "type": "Branch"}
            else:
                x={'enable': 'true', 'rtmap_inbound': 'default_rtmap_bgp_inbound_br', 'import_rtes': 'true',
                   'export_map': 4294967295, 'next_hop_self': 'false', 'password': '', 'gms_marked': 'false', 'ka': 30,
                   'hold': 90, 'in_med': 0, 'lcl_interface': 'any', 'self': (lab_credentials.get('ip_1714')),
                   'rtmap_outbound': 'default_rtmap_bgp_outbound_br', 'remote_as': 100, 'type': 'Branch'}
            if data != {}:
                if data.get('n_ip')!=None:
                    x.update(data)
                    x.update({'self' : x['n_ip']})
                    del x['n_ip']
                else:
                    x.update(data)
            d={}
            d[x['self']]=x
            d.update(o)
            #logging.info("BGP neighbour configuration to be configured:\n{}".format(d))
            url='bgp/config/vrfs/{}/neighbor'.format(vrf_id)
            o=appliancePostBySp(url,d,appliance)
            self.step.genStep("{}".format(o))
            return True

    def configbgp(self, appliance, vrfname='Default', **data):
        d={'rtr_id': (lab_credentials.get('ip_2633')), 'graceful_restart_en': 'false', 'enable': 'true', 'enable_gms_marked': 'false',
           'max_restart_time': 120, 'log_nbr_msgs': 'true', 'remote_as_path_advertise': 'true', 'asn': 100, 'stale_path_time': 150}
        if data != {}:
            d.update(data)
        #vrf_id = self.get_segment_id(vrfname)
        segments = self.get_segments()
        for segment in segments:
            logging.info(segment)
            if segment["name"] == vrfname:
                vrf_id = segment["id"]
                break
        url='bgp/config/vrfs/{}/system'.format(vrf_id)
        o=appliancePostBySp(url,d,appliance)
        self.step.genStep("{}".format(o))
        return True

    def ValidateBGPStatus(self,Nbr_IP,appliance=None,vrf_name='Default',exp_state='Established',retry=10,wait=6):
        if appliance == None:
            appliance=self.spsessions[0]
        #ID=self.get_segment_id(vrf_name)
        segments = self.get_segments()
        for segment in segments:
            logging.info(segment)
            if segment["name"] == vrf_name:
                ID = segment["id"]
                break
        while(retry>0):
            o=self.BgpNeighbour(appliance,ID)
            self.step.genInfo("o is %s" % o)
            self.step.genInfo("o.get(Nbr_IP) is %s" % o.get(Nbr_IP))
            #self.step.genInfo("o[Nbr_IP]['State']"% o[Nbr_IP]['State'])
            if o == {} or o.get(Nbr_IP) == None or o[Nbr_IP]['State'] != exp_state:
                time.sleep(6)
                retry=retry-1
                continue
            self.step.genStep("BGP peering state is as expected with {}".format(Nbr_IP))
            return True
        else:
            self.step.genStep("BGP peering state is not as expected with {}. Expected: {}\nActual o/p: {}".format(Nbr_IP,exp_state,o))
            return False



    def configBGPVR(self, session, neighbor=None, asn=100, remote_asn=100, via_loopback=True, from_interface=""):
        """
        auto6-vr2#show running-config | s bgp
        router bgp 300
         bgp log-neighbor-changes
         redistribute connected
         redistribute static
         neighbor <redacted-ip> remote-as 100
         neighbor <redacted-ip> update-source Loopback0
        """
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

        session.execute("router bgp %d" % asn)
        session.execute("bgp log-neighbor-changes")
        session.execute("redistribute connected")
        session.execute("redistribute static")
        session.execute("neighbor %s remote-as %d" % (neighbor, remote_asn))
        if asn != remote_asn:
            session.execute("neighbor %s ebgp-multihop 3" % neighbor)
        if via_loopback:
            session.execute("neighbor %s update-source loopback 0" % neighbor)  # use loopback to reach neighbor
        elif from_interface != "":
            session.execute("neighbor %s update-source %s" % (neighbor, from_interface))
        session.execute("end")
        session.execute("write")

    def configVRRoute(self, session, routes=[]):
        session.execute("configure terminal")
        for route in routes:
            session.execute(route)  # add route to loopback of appliance

        session.execute("end")
        session.execute("write")

    def BgpNeighbour(self, appliance=None, ID=0):
        if appliance == None:
            appliance=self.spsessions[0]
        k=["Local IP", "Nbr IP",  "Router ID", "ASN", "State"]
        p='(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)'
        r={}
        o=appliance.execute('show bgp segment {} neighbors'.format(ID))
        o=re.findall(p+'[ ]+'+p+'[ ]+'+p+'[ ]+[0-9]+[ ]+[a-zA-Z]+',o)
        if o == []:
            return r
        for x in o:
            a=x.split()
            r[a[1]]=dict(list(zip(k,a)))
        logging.info("{}".format(r))
        return r

    def add_route_vrf(self, sps=None, prefix=("0.0.0.0/0"), nexthop=("0.0.0.0"), interface="default", metric=50, dir="ANY",
                      vrf="Default"):
        self.step.genStep("Adding route for vrf %s" % vrf)
        if sps is None:
            sps = self.sps
        #vrf_id = self.get_segment_id(segment=vrf)
        segments = self.get_segments()
        for segment in segments:
            logging.info(segment)
            if segment["name"] == vrf:
                vrf_id = segment["id"]
                break
        route_data = {
            "prefix": {
                prefix: {
                    "nhop": {
                        nexthop: {
                            "interface": {
                                interface: {
                                    "comment": "Automation",
                                    "metric": metric,
                                    "dir": dir,
                                    "gms_marked": False
                                }
                            }
                        }
                    }
                }
            }
        }
        tail_url = RestURL.VRF_SUBNETS3_CONFIGURED % str(vrf_id)
        list(map(lambda x: appliancePostBySp(tail_url, route_data, x), sps))
        self.step.genInfo("route added for vrf %s" % vrf)

    def createIpsecTunnelCLI(self, spsession, tunnel_name="", s_ip="", d_ip="", key=""):
        for i in range(10):
            output = spsession.execute("interface tunnel %s create %s %s 100 auto ipsec_ip" % (tunnel_name, s_ip, d_ip))
            if "exists" in output:
                self.step.genInfo("Remove not completed, try again")
                spsession.execute("no interface tunnel %s" % tunnel_name)
                time.sleep(25)
                #spsession.execute("interface tunnel %s create %s %s 100 auto ipsec_ip" % (tunnel_name, s_ip, d_ip))
                pass
            else:
                break
        spsession.execute("interface tunnel %s ipsec preshared-key %s" % (tunnel_name, key))
        spsession.execute("interface tunnel %s ipsec ike-version 1" % tunnel_name)
        spsession.execute("interface tunnel %s ipsec ike-id-local %s" % (tunnel_name, s_ip))
        spsession.execute("interface tunnel %s admin up" % tunnel_name)
        spsession.execute("wr m")

    def configVR(self, vrsess, cmd_list=""):
        list(map(lambda x: vrsess.execute(x), cmd_list))

    def configVRDisablePaging(self, vrsess):
        vrsess.execute("terminal length 0")


    def createVTIInterfaceCLI(self, spsession, local_ip="", ipsec_tunnel="", vti_interface="", interface_type="wan", vrf_name ="Default",zone_name="Default"):

        #vrf_id=self.get_segment_id(vrf_name)
        segments = self.get_segments()
        for segment in segments:
            logging.info(segment)
            if segment["name"] == vrf_name:
                vrf_id = segment["id"]
                break
        zone_id=self.get_zone_id_vrf(vrf_name,zone_name)
        self.step.genInfo("Zone Id of VRf Name %s is %d" % (vrf_name,zone_id))
        #interface vti0 virtual vti ipaddress <redacted-ip> netmask 255.255.255.0 tunnel VR2_IPSEC2
        spsession.execute("no interface %s virtual vti" % (vti_interface))
        time.sleep(10)
        spsession.execute(("interface %s virtual vti ipaddress %s netmask 255.255.255.0 tunnel %s") % (vti_interface, local_ip, ipsec_tunnel))
        spsession.execute(
            "internal set modify - /net/if2/config/virtual/vti/%s/vrf_id value uint16 %d" % (vti_interface, vrf_id))
        spsession.execute("internal set modify - /net/if2/config/virtual/vti/%s/zone value uint16 %d" % (vti_interface, int(zone_id)))
        spsession.execute("internal set modify - /net/if2/config/virtual/vti/%s/side value string %s" % (vti_interface, interface_type))
        spsession.execute("wr m")
        time.sleep(15)


    def deleteVTIInterfaceCLI(self, spsession, vti_interface=""):
        spsession.execute("interface %s shutdown" % vti_interface)
        spsession.execute("no interface %s virtual vti" % vti_interface)

    def permitBGPinDefaultRouteMap(self,sps):

        for sp in sps:

            post_data = {"default_rtmap_to_subsh":{"map_type":"subshare-out",
            "prio":{"65505":{"set":{"action":"permit"},"match":{"src_proto":"local"},
            "comment":"","gms_marked":"false","enabled":"true"},"65525":{"set":{"action":"deny"},
            "match":{"src_proto":"ospf"},"comment":"","gms_marked":"false","enabled":"true"},
            "65535":{"set":{"action":"permit"},"match":{"src_proto":"bgp"},"comment":"",
            "gms_marked":"false","enabled":"true"}}}}


            appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT,post_data,sp)


    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.abortTraffic()
            self.resetFlows()
            list(map(lambda x: x.execute("write memory"), self.spsessions))
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
