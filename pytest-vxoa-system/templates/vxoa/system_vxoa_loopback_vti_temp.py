import lab_credentials
from testsuites.system.common.system_helpers import FlowsHelpers, DhcpHelpers
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *

class SystemVxoaLoopbackVTITemp(SystemVxoaTemp, FlowsHelpers):
    """
    author: ytan
    """
    #Overload the 'init' method to initialize or change variable
    def init(self):
        pass

    #Overload the 'after' method for some special cases
    def after(self):
        pass

    def before(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tgs_info = createSpecificTgInfos(['auto6-tga'], params_match_rule = 'full')
        self.tga = self.tgs_info[0]  # Traffic Generator A

        self.sps = [
            ApMgmGlobals.getApplianceByIndex('a'),
            ApMgmGlobals.getApplianceByIndex('b'),
        ]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.vr_names = ["auto6-vr5"]
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)

        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.beyond8200 = compareApplianceVersion(self.spsessions[1], (lab_credentials.get('ip_0367')))
        self.beyond8210 = compareApplianceVersion(self.spsessions[1], (lab_credentials.get('ip_0368')))
        self.beyond9460 = compareApplianceVersion(self.spsessions[1], (lab_credentials.get('ip_0437')))

        self.version = getApplianceVersion(self.spsessions[1], ret='full')

        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        self.enableSubnetSharingAndAddLocal()
        self.nextId_data = {"nextId": 1}
        postGmsRestSession(GmsRestURL.ZONES_NEXT_ID, self.nextId_data)
        
        self.init()

    def configVR(self, vrsess, cmd_list=""):
        logger.info("Configuring VR with commands: %s" % cmd_list)
        list(map(lambda x: vrsess.execute(x), cmd_list))

    def configVRDisablePaging(self, vrsess):
        vrsess.execute("terminal length 0")

    def systemLoopbackVTITemp(self):
        self.before()
        self.after()

    def createLoopbackInterface(self, spsession, interface_name='', ip_address='', netmask='', zone=0):
        self.step.genInfo('Execute command: interface %s virtual loopback ipaddress %s netmask %s' % (interface_name, ip_address, netmask))
        spsession.execute("interface %s virtual loopback ipaddress %s netmask %s" % (interface_name, ip_address, netmask))
        time.sleep(0.5)
        val = self.before
        if zone != 0:
            spsession.execute("internal set modify - /net/if2/config/virtual/loopback/%s/zone value uint16 %d" % (interface_name, zone))

    def verifyLoopbackInterface(self, spsession, interface_name='', ip_address='', netmask=''):
        output = spsession.execute("show interfaces %s" % interface_name)
        lines = output.splitlines()
        actual_got = 0
        for line in lines:
            if ('ip address' in line.lower() or 'ipv4 address' in line.lower()) and ip_address in line.lower():
                actual_got = actual_got + 1
            if 'netmask' in line.lower() and netmask in line.lower():
                actual_got = actual_got + 1
            if ('ipv6 address' in line.lower() and (ip_address + '/' + netmask) in line.lower()):
                actual_got = actual_got + 2
        assert_true(actual_got == 2)

    def deleteLoopbackInterface(self, spsession, interface_name=''):
        spsession.execute("no interface %s virtual loopback" % interface_name)
        time.sleep(2)
        self.step.genInfo("Check interface removed.")
        spsession.execute("show interface %s" % interface_name)

    def createIpsecTunnelCLI(self, spsession, tunnel_name="", s_ip="", d_ip="", key=""):
        for i in range(10):
            output = spsession.execute("interface tunnel %s create %s %s 100 auto ipsec_ip" % (tunnel_name, s_ip, d_ip))
            if "exists" in output:
                self.step.genInfo("Remove not completed, try again")
                spsession.execute("no interface tunnel %s" % tunnel_name)
                time.sleep(5)
                pass
            else:
                break
        spsession.execute("interface tunnel %s ipsec preshared-key %s" % (tunnel_name, key))
        spsession.execute("interface tunnel %s ipsec ike-version 1" % tunnel_name)
        spsession.execute("interface tunnel %s ipsec ike-id-local %s" % (tunnel_name, s_ip))
        spsession.execute("interface tunnel %s admin up" % tunnel_name)
        spsession.execute("wr m")

    def createVTIInterfaceCLI(self, spsession, local_ip="", ipsec_tunnel="", vti_interface="", interface_type="wan", zone=0):
        spsession.execute(("interface %s virtual vti ipaddress %s netmask 255.255.255.0 tunnel %s") % (vti_interface, local_ip, ipsec_tunnel))
        spsession.execute("internal set modify - /net/if2/config/virtual/vti/%s/zone value uint16 %d" % (vti_interface, zone))
        spsession.execute("internal set modify - /net/if2/config/virtual/vti/%s/side value string %s" % (vti_interface, interface_type))
        spsession.execute("wr m")

    def modifyVTIIPAddress(self, spsession, local_ip="", vti_interface=""):
        spsession.execute(("interface %s virtual vti ipaddress %s netmask 255.255.255.0") % (vti_interface, local_ip))
        spsession.execute("wr m")

    def verifyIpsecTunnelUp(self, spsession, tunnel="bgp_ipsec"):
        output = ""
        for i in range(30):
            output = spsession.execute("show tunnel %s" % tunnel)
            if "Up - Active" in output:
                break
            else:
                time.sleep(10)
        assert_true("Up - Active" in output, "Ipsec tunnel is not up")

    def verifyVTIInterface(self, spsession, vti_interface="", ip_address=""):
        actual_got = 0
        for i in range(20):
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
                time.sleep(5)
        assert_true(actual_got == 2)

    def createVTIInterfaceRestAPI(self, sp, local_ip="", ipsec_tunnel="", vti_interface="", interface_type="wan", zone=0):
        json_data = {vti_interface: {"nmask": 24, "zone": zone, "admin": True, "label": "", "ipaddr": local_ip, "side": interface_type,
                             "tunnel": ipsec_tunnel}}
        appliancePostBySp("/virtualif/vti", json_data, sp)

    def createLoopbackInterfaceRestAPI(self, sp, local_ip="", loopback_interface="", zone=0):
        json_data = {loopback_interface: {"nmask": 24, "zone": zone, "admin": True, "label": "", "ipaddr": local_ip}}
        appliancePostBySp("/virtualif/loopback", json_data, sp)

    def deleteVTIInterfaceCLI(self, spsession, vti_interface=""):
        spsession.execute("no interface %s virtual vti" % vti_interface)

    def deleteIpsecTunnelCLI(self, spsession, tunnel_name=""):
        spsession.execute("no interface tunnel %s" % tunnel_name)
        spsession.execute("wr m")

    def config_Loopback_VR(self, vrsession, loopback_ip=(lab_credentials.get('ip_2507'))):
        # interface Loopback0
        # ip address <redacted-ip> 255.255.255.0
        loopback_cli = ["conf t", "interface Loopback0", ("ip address %s 255.255.255.0") % loopback_ip, "end"]
        for x in loopback_cli:
            vrsession.execute(x)

    def unconfig_Loopback_VR(self, vrsession):
        loopback_cli = ["conf t", "no interface Loopback0", "end"]
        for x in loopback_cli:
            vrsession.execute(x)

    def getFlowDetailRestByIPs(self, col=17, val='2401', ips=[], other_app='yes'):
        # Get flow details via Rest URL.
        # col: column number
        # val: matched value
        # Return: a dict, flow details
        flows_get = []
        if len(ips) == 0:
            flows = [x for x in applianceGet(RestURL.FLOWS, other_app)['flows'] if val.lower() in str(x[col]).lower()]
        else:
            flows = [x for x in applianceGet(RestURL.FLOWS, other_app)['flows'] if val.lower() in str(x[col]).lower() and sorted([str(x[9]), str(x[16])]) == sorted(ips)]
        details = {}
        for flow in flows:
            details = {}
            raw_info = applianceGet(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), other_app)
            for info in raw_info:
                for tab in list(info.keys()):
                    tab = str(tab).strip()
                    details[tab] = {}
                    for sec in list(info[tab].keys()):
                        sec = str(sec).strip()
                        details[tab][sec] = {}
                        for dtl in info[tab][sec]:
                            for key in list(dtl.keys()):
                                details[tab][sec][str(key).strip()] = ' '.join(
                                    str(dtl[key]).replace('<br>', ' ').split())
            flows_get.append(details)
        return flows_get

    def restoreLabels(self):
        for num, sess in enumerate(self.spsessions):
            cmds = [x for x in self.sps[num]['init_script'].split('\r\n') if "label" in x]
            list(map(lambda x: sess.execute(x), cmds))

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

    def configVRRoute(self, session, routes=[]):
        session.execute("configure terminal")
        for route in routes:
            session.execute(route)  # add route to loopback of appliance
        session.execute("end")

    def configBGPAppliance(self, session, router_id=(lab_credentials.get('ip_0013')), neighbor=None, asn=0, remote_asn=50, vti_interface="vti0", adjacency="single-hop"):
        session.execute("bgp asn %d" % asn)
        if self.beyond8200:
            session.execute("bgp neighbor %s local-interface %s" % (neighbor, vti_interface))
        if self.beyond8210:
            session.execute("bgp neighbor %s remote-as %d" % (neighbor, remote_asn))
            self.configRouting821(session)
            session.execute("bgp neighbor %s route-map route_map_bgp_inbound inbound" % neighbor)
            session.execute("bgp neighbor %s route-map route_map_bgp_outbound outbound" % neighbor)
        else:
            session.execute("bgp neighbor %s remote-as %d branch" % (neighbor, remote_asn))
        if adjacency == "multi-hop":
            session.execute("no bgp neighbor %s single-hop" % neighbor)
        else:
            session.execute("bgp neighbor %s single-hop" % neighbor)
        session.execute("bgp router-id %s" % router_id)
        session.execute("wr m", timeout=50)
        session.execute("bgp enable", timeout=50)

    def enableBGPAppliance(self, session, router_id=(lab_credentials.get('ip_0013')), asn=0):
        """
        bgp asn 100
        bgp router-id <redacted-ip>
        bgp enable
        bgp neighbor <redacted-ip> local-interface vti0
        bgp neighbor <redacted-ip> remote-as 50
        bgp neighbor <redacted-ip> local-interface vti1
        bgp neighbor <redacted-ip> remote-as 100
        """
        session.execute("bgp asn %d" % asn)
        session.execute("bgp router-id %s" % router_id)
        session.execute("wr m", timeout=50)
        session.execute("bgp enable", timeout=50)

    def configNeighbourAppliance(self, session, neighbor=None, remote_asn=50, vti_interface="vti0", adjacency="single-hop"):
        if self.beyond8200:
            session.execute("bgp neighbor %s local-interface %s" % (neighbor, vti_interface))
        if self.beyond8210:
            session.execute("bgp neighbor %s remote-as %d" % (neighbor, remote_asn))
            self.configRouting821(session)
            session.execute("bgp neighbor %s route-map route_map_bgp_inbound inbound" % neighbor)
            session.execute("bgp neighbor %s route-map route_map_bgp_outbound outbound" % neighbor)
        else:
            session.execute("bgp neighbor %s remote-as %d branch" % (neighbor, remote_asn))
        if adjacency == "multi-hop":
            session.execute("no bgp neighbor %s single-hop" % neighbor)
        else:
            session.execute("bgp neighbor %s single-hop" % neighbor)
        session.execute("wr m", timeout=50)

    def configRouting821(self, session):
        # session.execute("rtmap route_map_bgp_inbound 10 enable")
        session.execute("internal set modify - /cn/routing/rtmap/config/map/route_map_bgp_inbound/map_type value string bgp-inbound")
        session.execute("internal set modify - /cn/routing/rtmap/config/map/route_map_bgp_outbound/map_type value string bgp-outbound")
        session.execute("rtmap route_map_bgp_inbound 10 match matchstr src_proto:bgp")
        session.execute("rtmap route_map_bgp_inbound 10 set setstr action:permit")
        # session.execute("rtmap route_map_bgp_outbound 10 enable")
        session.execute("rtmap route_map_bgp_outbound 10 match matchstr src_proto:local")
        session.execute("rtmap route_map_bgp_outbound 10 set setstr action:permit")
        # session.execute("rtmap route_map_bgp_outbound 20 enable")
        session.execute("rtmap route_map_bgp_outbound 20 match matchstr src_proto:subshare")
        session.execute("rtmap route_map_bgp_outbound 20 set setstr action:permit")
        # session.execute("rtmap route_map_bgp_outbound 30 enable")
        session.execute("rtmap route_map_bgp_outbound 30 match matchstr src_proto:bgp")
        session.execute("rtmap route_map_bgp_outbound 30 set setstr action:permit")
        # session.execute("rtmap route_map_bgp_outbound 40 enable")
        session.execute("rtmap route_map_bgp_outbound 40 match matchstr src_proto:ss-bgp")
        session.execute("rtmap route_map_bgp_outbound 40 set setstr action:permit")
        # session.execute("rtmap route_map_bgp_outbound 50 enable")
        session.execute("rtmap route_map_bgp_outbound 50 match matchstr src_proto:ss-ospf")
        session.execute("rtmap route_map_bgp_outbound 50 set setstr action:permit")
        session.execute("wr m")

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

    def createTunnels(self, spsessions, ip_pairs, mode):
        self.tunnel_names = []
        self.step.genStep("Use CLI to create tunnels using the interfaces.")
        int_pairs = ip_pairs
        for i, sess in enumerate(spsessions):
            hostname = re.findall(r'Hostname: (\S*)', sess.execute("show hosts"))[0]
            names = []
            for pair in int_pairs:
                local_ip = pair[0] if i == 0 else pair[1]
                remote_ip = pair[1] if i == 0 else pair[0]
                tunnel_name = "%s_%s_to_%s" % (hostname, local_ip.replace(".", "_"), remote_ip.replace(".", "_"))
                names.append(tunnel_name)
                if mode == "ipsec" or mode == "gre":
                    sess.execute("interface tunnel %s create %s %s 32 auto gre" % (tunnel_name, local_ip, remote_ip))
                else:
                    sess.execute(
                        "interface tunnel %s create %s %s 32 auto %s" % (tunnel_name, local_ip, remote_ip, mode))
                if mode == "ipsec":
                    sess.execute("interface tunnel %s ipsec preshared-key ecorg" % tunnel_name)
                    sess.execute("interface tunnel %s ipsec enable" % (tunnel_name))
                sess.execute("interface tunnel %s admin up" % tunnel_name)
            self.tunnel_names.append(names)

        for i, sess in enumerate(spsessions):
            for j in range(20):
                output = sess.execute("show tunnel %s" % self.tunnel_names[i][0])
                if "Up - " in output:
                    break
                else:
                    time.sleep(5)

    def enableSubnetSharingAndAddLocal(self):
        self.step.genStep("Enable subnet sharing and add local subnets.")
        subents = {"auto_subnet":{"self":True,"vrf":{"0":{"add_local_lan":True,"add_local_wan":True}}}}
        self.indexes = ['a', 'b']
        list(map(lambda x: appliancePostByIndex(RestURL.SYSTEM, subents, x), self.indexes))

    def reboot(self, index=0):
        self.spsessions[index].execute("wr m")
        self.spsessions[index].execute("reboot noconfirm")
        session.waitForAppliancesToReboot([self.spsessions[index]])
        self.step.genStep("Wait 50 seconds to reboot spa")
        time.sleep(90)
        self.step.genStep("Regain appliance session")
        self.spsessions[index].close()
        self.spsessions[index] = ApplianceSession(self.sps[index])

    def addFirewallZoneByRest(self, zones = {"1":{"name":"LAN_Zone"}}):
        # {"1":{"name":"aaa"}}
        postGmsRestSession(GmsRestURL.ZONES, zones)

    def configureSecurityPolicies(self, secmaps = {}, sps = None):
        appliancePostBySp(RestURL.SECURITY_MAPS, secmaps, sps)

    #def verifyZone(self, spsession, find_strs=[]):
    #    for i in range(10):
    #        logging.info("Iteration: %s/10; Interval: 3 seconds" % (i+1))
    #        find_all = False
    #        output = spsession.execute("tunbug nii")
    #        lines = output.splitlines()
    #        for line in lines:
    #            if line == '':
    #                continue
    #            find = 0
    #            for find_str in find_strs:
    #                if find_str in line:
    #                    find = find + 1
    #                else:
    #                    break
    #            if find == len(find_strs) and "DOWN" not in line:
    #                find_all = True
    #                break
    #        if find_all:
    #            return True
    #        else:
    #            time.sleep(3)
    #    return False

    def verifyZone(self, spsession, name=None, ip="", zone=None, tunnel=""):
        for i in range(10):
            logging.info("Iteration: %s/10; Interval: 3 seconds" % (i+1))
            output = spsession.execute("tunbug nii")
            lines = output.splitlines()
            for line in lines:
                if line == '':
                    continue
                if "name:%s" % name in line and "zone:%s" % zone in line and ip in line and tunnel in line:
                    return True
            time.sleep(3)
        return self.verifyZone_method2(spsession, name=name, ip=ip, zone=zone, tunnel=tunnel)

    def verifyZone_method2(self, spsession, name=None, ip="", zone=None, tunnel=""):
        for i in range(10):
            logging.info("Iteration: %s/10; Interval: 3 seconds" % (i+1))
            output = spsession.execute("tunbug nii")
            if re.search("owner %s.*%s.*zone %s.*%s" % (name, ip, zone, tunnel), output, re.DOTALL):
                return True
            else:
                time.sleep(3)
        return self.verifyZone_method3(spsession, name=name, ip=ip, zone=zone, tunnel=tunnel)

    def verifyZone_method3(self, spsession, name=None, ip="", zone=None, tunnel=""):
        for i in range(10):
            logging.info("Iteration: %s/10; Interval: 3 seconds" % (i+1))
            output = spsession.execute("tunbug nl3")
            if re.search("owner %s.*%s.*zone %s.*%s" % (name, ip, zone, tunnel), output, re.DOTALL):
                return True
            else:
                time.sleep(3)
        return self.verifyZone_method4(spsession, name=name, ip=ip, zone=zone, tunnel=tunnel)

    def verifyZone_method4(self, spsession, name=None, ip="", zone=None, tunnel=""):
        for i in range(10):
            logging.info("Iteration: %s/10; Interval: 3 seconds" % (i+1))
            output = spsession.execute("tunbug nl3")
            if re.search("%s:.*%s.*Zone id %s" % (name, ip, zone), output, re.DOTALL):
                return True
            else:
                time.sleep(3)
        return False

    def updateZoneForDeployment(self, sps = None, interface_name="", zone_value=0):
        deployment = applianceGetBySp(RestURL.DEPLOYMENT, sps)

        for interface in deployment['modeIfs']:
            if interface["ifName"] == interface_name:
                interface["applianceIPs"][0]["zone"] = zone_value

            if interface_name.startswith("%s." % interface["ifName"]):
                for ip in interface["applianceIPs"]:
                    if "vlan" in list(ip.keys()) and ip["vlan"] == int(interface_name.split(".")[1]):
                        ip["zone"] = zone_value

        ret = appliancePostBySp(RestURL.DEPLOYMENT, deployment, sps)
        self.step.genInfo("Post API return value: %s" % ret)

    def tearDown_Case(self):
        pass

    def removeRouteMaps(self, sps):
        if self.beyond8210:
            mapType=["bgp-inbound", "bgp-outbound"]
            for i in mapType:
                json_data = applianceGetBySp("redistributionMaps?mapType=%s" % i, sps)
                if "route_map_bgp_inbound" in json_data:
                    del json_data["route_map_bgp_inbound"]
                if "route_map_bgp_outbound" in json_data:
                    del json_data["route_map_bgp_outbound"]
                self.step.genInfo(json_data)
                appliancePostBySp("redistributionMaps?mapType=%s" % i, json_data, sps)


    def verifyTraffic(self, ips=[], from_tunnel="", to_tunnel="", sec={}):
        find = False
        for i in range(30):
            logging.info("Iteration: %s/30; Interval: 10 seconds" % (i+1))
            flow_data = self.getFlowDetailRestByIPs(col=17, val='0', ips=ips, other_app="yes")
            if len(flow_data) > 0:
                find = False
                for json_data in flow_data:
                    route_data = json_data['General']['Route']
                    self.step.genInfo(route_data)
                    if from_tunnel == "None" or from_tunnel == "":
                        route_data["Tx Action"] = from_tunnel
                    if "Rx Action" in list(route_data.keys()) and to_tunnel in route_data["Rx Action"] and "Tx Action" in list(route_data.keys()) and from_tunnel in route_data["Tx Action"]:
                        if len(sec) > 0:
                            sec_data = json_data['General']['Security']
                            find = True
                            for sec_key in list(sec.keys()):
                                if sec_key in list(sec_data.keys()) and sec[sec_key] not in sec_data[sec_key]:
                                    find = False
                                    break
                        else:
                            find = True

            if find:
                break
            else:
                time.sleep(10)

        assert_true(find, "There is no expected flow.")

    def verifyTraffic_2(self, ips=[], from_tunnel="", to_tunnel="", sec={}):
        find = False
        for i in range(30):
            logging.info("Iteration: %s/30; Interval: 10 seconds" % (i+1))
            flow_data = self.getFlowDetailRestByIPs(col=17, val='0', ips=ips, other_app="yes")
            if len(flow_data) > 0:
                find = False
                for json_data in flow_data:
                    route_data = json_data['General']['Route']
                    self.step.genInfo(route_data)
                    if from_tunnel == "None" or from_tunnel == "":
                        route_data["Tx Action"] = from_tunnel
                    if "Tx Action" in list(route_data.keys()):
                        if from_tunnel in route_data["Tx Action"]:
                            self.step.genInfo("TX Action as Expected")
                    if "Rx Action" in list(route_data.keys()) and to_tunnel in route_data["Rx Action"]:
                        self.step.genInfo("Rx Action as Expected")
                        if len(sec) > 0:
                            sec_data = json_data['General']['Security']
                            find = True
                            for sec_key in list(sec.keys()):
                                if sec_key in list(sec_data.keys()) and sec[sec_key] not in sec_data[sec_key]:
                                    find = False
                                    self.step.genInfo("Security Values as Expected")
                                    break
                        else:
                            find = True

            if find:
                break
            else:
                time.sleep(10)

        assert_true(find, "There is no expected flow.")

    def verifyTrafficWanLan(self, ips=[], from_tunnel="", to_tunnel="", lan_tx="", lan_rx="", sec={}, col=17, val='0', other_app="yes"):
        find = False
        for i in range(30):
            logging.info("Iteration: %s/30; Interval: 10 seconds" % (i+1))
            flow_data = self.getFlowDetailRestByIPs(col=col, val=val, ips=ips, other_app=other_app)
            self.step.genInfo("flow_data is:\n %s" % flow_data)
            if len(flow_data) > 0:
                find = False
                for json_data in flow_data:
                    find = False
                    route_data = json_data['General']['Route']
                    self.step.genInfo(route_data)
                    if from_tunnel == "None" or from_tunnel == "":
                        route_data["Tx Action"] = from_tunnel
                    if lan_tx == "None" or lan_tx == "":
                        route_data["LAN Tx Action"] = lan_tx
                    if lan_rx == "None" or lan_rx == "":
                        route_data["LAN Rx Action"] = lan_rx
                    if "Tx Action" not in list(route_data.keys()):
                        route_data["Tx Action"] = ""
                    if to_tunnel in route_data["Rx Action"] and from_tunnel in route_data["Tx Action"] and lan_tx in \
                            route_data["LAN Tx Action"] and lan_rx in route_data["LAN Rx Action"]:
                        self.step.genInfo("Tx Action and Rx Action are expected")
                        if len(sec) > 0:
                            self.step.genInfo("Check security")
                            sec_data = json_data['General']['Security']
                            self.step.genInfo(sec_data)
                            find = True
                            for sec_key in list(sec.keys()):
                                if sec_key in list(sec_data.keys()) and sec[sec_key] not in sec_data[sec_key]:
                                    self.step.genInfo("Security is not expected, expected: %s, actual: %s" % (
                                    sec[sec_key], sec_data[sec_key]))
                                    find = False
                                    break
                            if find:
                                break
                        else:
                            find = True
                            break

            if find:
                break
            else:
                time.sleep(10)

        assert_true(find, "There is no expected flow.")

    def verifyTrafficWanLan_2(self, ips=[], from_tunnel="", to_tunnel="", lan_tx="", lan_rx="", sec={}, col=17, val='0', other_app="yes"):
        find = False
        for i in range(30):
            logging.info("Iteration: %s/30; Interval: 10 seconds" % (i+1))
            flow_data = self.getFlowDetailRestByIPs(col=col, val=val, ips=ips, other_app=other_app)
            self.step.genInfo("flow_data is:\n %s" % flow_data)
            if len(flow_data) > 0:
                find = False
                for json_data in flow_data:
                    find = False
                    route_data = json_data['General']['Route']
                    self.step.genInfo(route_data)
                    if to_tunnel in route_data["Rx Action"] and from_tunnel in route_data["Tx Action"]:
                        self.step.genInfo("Tx Action and Rx Action are expected")
                        if len(sec) > 0:
                            self.step.genInfo("Check security")
                            sec_data = json_data['General']['Security']
                            self.step.genInfo("Security Expected: %s" % sec)
                            self.step.genInfo("Security Actual: %s" % sec_data)
                            find = True
                            for sec_key in list(sec.keys()):
                                if sec_key in list(sec_data.keys()) and sec[sec_key] not in sec_data[sec_key]:
                                    self.step.genInfo("Security is not expected, expected: %s, actual: %s" % (
                                    sec[sec_key], sec_data[sec_key]))
                                    find = False
                                    break
                            if find:
                                break
                        else:
                            find = True
                            break

            if find:
                break
            else:
                time.sleep(10)

        assert_true(find, "There is no expected flow.")

    def verifyTrafficRouting(self, ips=[], lan_routing="", wan_routing="", other_app="yes"):
        find = False
        for i in range(30):
            logging.info("Iteration: %s/30; Interval: 10 seconds" % (i+1))
            flow_data = self.getFlowDetailRestByIPs(col=17, val='0', ips=ips, other_app=other_app)
            if len(flow_data) > 0:
                find = False
                for json_data in flow_data:
                    route_data = json_data['General']['Route']
                    self.step.genInfo(route_data)

                    logging.info("WAN routing:- Expected: %s, Actual: %s" % (wan_routing, route_data["WAN routing"]))
                    logging.info("LAN routing:- Expected: %s, Actual: %s" % (lan_routing, route_data["LAN routing"]))
                    if "WAN routing" in list(route_data.keys()) and wan_routing in route_data["WAN routing"] and "LAN routing" in list(route_data.keys()) and lan_routing in route_data["LAN routing"]:
                        find = True
                        break

            if find:
                break
            else:
                time.sleep(10)

        assert_true(find, "There is no expected flow.")

    def configVLANOnVR(self, session, num=1, start=131, interface_name="GigabitEthernet3"):
        self.step.genStep("Config VLAN on VR")
        session.execute('conf t')
        for vlan_id in range(start, start + num):
            vlan_name = "%s.%d" % (interface_name, vlan_id)
            vlan_ip = "10.22.%d.254" % vlan_id
            session.execute('no interface %s' % vlan_name)
            session.execute('interface %s' % vlan_name)
            # NOTE: make sure to execute 'encapsulation dot1Q ...' before the 'ip address ...'
            session.execute('encapsulation dot1Q %s' % vlan_id)
            session.execute('no shut')
            session.execute(('ip address %s 255.255.255.0') % vlan_ip)
            session.execute('exit')
        session.execute('end')
        time.sleep(10)
        session.execute("term len 0")
        ret = session.execute('show run | section interface %s' % interface_name)
        self.step.genInfo("\r\n" + ret + "\r\n")

    def unConfigVLANOnVR(self, session, num=1, start=131, interface_name="GigabitEthernet3"):
        self.step.genStep("Unconfig VLAN on VR")
        session.execute('conf t')
        for vlan_id in range(start, start + num):
            vlan_name = "%s.%d" % (interface_name, vlan_id)
            session.execute('no interface %s' % vlan_name)
        session.execute('exit')
        #session.execute('end')
        time.sleep(10)
        session.execute("term len 0")
        ret = session.execute('show run | section interface %s' % interface_name)
        self.step.genInfo("\r\n" + ret + "\r\n")

    def configureSubInterfaceVLANId(self, json_data, interface_name="lan0", vlan_ip="", vlan_id=10, next_hop="", sps=None):
        subInterface_data = {
          "ip": vlan_ip,
          "mask": "24",
          "vlan": str(vlan_id),
          "subif": None,
          "wanNexthop": next_hop if interface_name.startswith("wan") else "",
          "wanSide": False if interface_name.startswith("lan") else True,
          "lanSide": False if interface_name.startswith("wan") else True,
          "dhcp": False,
          "harden": 0,
          "behindNAT": "none",
          "label": "",
          "maxBW": {}
        }
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                mIf["applianceIPs"].append(subInterface_data)
                break
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, sps)
        self.step.genInfo(ret)

    def tearDown(self):
        try:
            self.tearDown_Case()
            time.sleep(100)
            self.step.genStep('Restore all settings.')
            if len(self.tgs_info) > 0:
                for tgs in self.tgs_info:
                    tgs["tgsess"].execute("killall ping")

            clearAllTgInfos(self.tgs_info)
            clearAllVRInfo(self.vrs)
            for spsession in self.spsessions:
                spsession.execute("bgp disable")
                spsession.execute("wr m")
            for i in range(2):
                json_data = {}
                try:
                    appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[i])
                    appliancePostBySp(RestURL.BGP_CONFIG_NEIGHBOR, json_data, self.sps[i])
                except Exception as e:
                    pass
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def config_vr1(self, vrsession):
        vr1_config = """
        !
        ip route <redacted-ip> 255.255.255.255 <redacted-ip>
        """

        logging.info("Config being applied on VR1: \n%s" % vr1_config)
        vr1_cmds = ["terminal length 0", "conf t"]
        for line in vr1_config.splitlines():
            vr1_cmds.append(line)
        vr1_cmds.append("end")
        self.config_vr(vrsession, cmd_list=vr1_cmds)

    def config_vr2(self, vrsession):
        vr2_config = """
!
crypto isakmp policy 1
 encr aes
 authentication pre-share
 group 2
 lifetime 21600
crypto isakmp key ecorg address <redacted-ip>
crypto isakmp key ecorg0 address <redacted-ip>
crypto isakmp keepalive 10 10 periodic
crypto isakmp profile ecvb
   keyring default
   self-identity address
   match identity address <redacted-ip> 255.255.255.255
crypto isakmp profile ecva
   keyring default
   self-identity address
   match identity address <redacted-ip> 255.255.255.255
!
crypto ipsec transform-set strong1 esp-aes esp-sha-hmac
 mode tunnel
!
crypto ipsec profile VTI
 set security-association lifetime seconds 21600
 set transform-set strong1
 set pfs group2
 set isakmp-profile ecvb
 responder-only
!
crypto ipsec profile VTI0
 set security-association lifetime seconds 21600
 set transform-set strong1
 set pfs group2
 set isakmp-profile ecva
 responder-only
!
interface Tunnel0
 description VTI-ecva-wan0
 ip address <redacted-ip> 255.255.255.0
 tunnel source <redacted-ip>
 tunnel mode ipsec ipv4
 tunnel destination <redacted-ip>
 tunnel protection ipsec profile VTI0
!
interface Tunnel1
 description VTI-ecvb-wan0
 ip address <redacted-ip> 255.255.255.0
 tunnel source <redacted-ip>
 tunnel mode ipsec ipv4
 tunnel destination <redacted-ip>
 tunnel protection ipsec profile VTI
!
ip route <redacted-ip> 255.255.255.255 <redacted-ip>
ip route <redacted-ip> 255.255.255.255 <redacted-ip>
!
"""
        logging.info("Config being applied on VR2: \n%s" % vr2_config)
        vr2_cmds = ["terminal length 0", "conf t"]
        for line in vr2_config.splitlines():
            vr2_cmds.append(line)
        vr2_cmds.append("end")
        self.config_vr(vrsession, cmd_list=vr2_cmds)

    def config_vr3(self, vrsession):
        vr3_config = """
!
crypto isakmp policy 1
 encr aes
 authentication pre-share
 group 2
 lifetime 21600
crypto isakmp key ecorg address <redacted-ip>
crypto isakmp key ecorg address <redacted-ip>
crypto isakmp keepalive 10 10 periodic
crypto isakmp profile ecvb
   keyring default
   self-identity address
   match identity address <redacted-ip> 255.255.255.255
!
crypto ipsec transform-set strong1 esp-aes esp-sha-hmac
 mode tunnel
!
crypto ipsec profile VTI
 set security-association lifetime seconds 900
 set transform-set strong1
 set pfs group2
 set isakmp-profile ecvb
 responder-only
!
interface Tunnel1
 description VTI-ecvb-wan0
 ip address <redacted-ip> 255.255.255.0
 tunnel source <redacted-ip>
 tunnel mode ipsec ipv4
 tunnel destination <redacted-ip>
 tunnel protection ipsec profile VTI
!
ip route <redacted-ip> 255.255.255.255 <redacted-ip>
"""
        logging.info("Config being applied on VR3: \n%s" % vr3_config)
        vr3_cmds = ["terminal length 0", "conf t"]
        for line in vr3_config.splitlines():
            vr3_cmds.append(line)
        vr3_cmds.append("end")
        self.config_vr(vrsession, cmd_list=vr3_cmds)


    def config_vr4(self, vrsession):
        vr4_config = """
!
crypto isakmp policy 1
 encr aes
 authentication pre-share
 group 2
 lifetime 21600
crypto isakmp key ecorg address <redacted-ip>
crypto isakmp keepalive 10 10 periodic
crypto isakmp profile ecvb
   keyring default
   self-identity address
   match identity address <redacted-ip> 255.255.255.255
!
crypto ipsec transform-set strong1 esp-aes esp-sha-hmac
 mode tunnel
!
crypto ipsec profile VTI
 set security-association lifetime seconds 900
 set transform-set strong1
 set pfs group2
 set isakmp-profile ecvb
 responder-only
!
interface Tunnel1
 description VTI-ecvb-wan0
 ip address <redacted-ip> 255.255.255.0
 tunnel source <redacted-ip>
 tunnel mode ipsec ipv4
 tunnel destination <redacted-ip>
 tunnel protection ipsec profile VTI
!
"""
        logging.info("Config being applied on VR4: \n%s" % vr4_config)
        vr4_cmds = ["terminal length 0", "conf t"]
        for line in vr4_config.splitlines():
            vr4_cmds.append(line)
        vr4_cmds.append("end")
        self.config_vr(vrsession, cmd_list=vr4_cmds)

    def config_vr5(self, vrsession):
        vr5_config = """
!
crypto isakmp policy 1
 encr aes
 authentication pre-share
 group 2
 lifetime 21600
crypto isakmp key ecorg address <redacted-ip>
crypto isakmp keepalive 10 10 periodic
crypto isakmp profile ecva-lan1
   keyring default
   self-identity address
   match identity address <redacted-ip> 255.255.255.255
!
crypto ipsec transform-set strong1 esp-aes esp-sha-hmac
 mode tunnel
!
crypto ipsec profile VTI
 set security-association lifetime seconds 21600
 set transform-set strong1
 set pfs group2
 set isakmp-profile ecva-lan1
 responder-only
!
interface Tunnel1
 description VTI-ecva-lan1
 ip address <redacted-ip> 255.255.255.0
 tunnel source <redacted-ip>
 tunnel mode ipsec ipv4
 tunnel destination <redacted-ip>
 tunnel protection ipsec profile VTI
!
"""
        logging.info("Config being applied on VR5: \n%s" % vr5_config)
        vr5_cmds = ["terminal length 0", "conf t"]
        for line in vr5_config.splitlines():
            vr5_cmds.append(line)
        vr5_cmds.append("end")
        self.config_vr(vrsession, cmd_list=vr5_cmds)

    def config_vr6(self, vrsession):
        vr6_config = """
!
crypto isakmp policy 1
 encr aes
 authentication pre-share
 group 2
 lifetime 21600
crypto isakmp key ecorg address <redacted-ip>
crypto isakmp keepalive 10 10 periodic
crypto isakmp profile ecvb
   keyring default
   self-identity address
   match identity address <redacted-ip> 255.255.255.255
!
crypto ipsec transform-set strong1 esp-aes esp-sha-hmac
 mode tunnel
!
crypto ipsec profile VTI
 set security-association lifetime seconds 21600
 set transform-set strong1
 set pfs group2
 set isakmp-profile ecvb
 responder-only
!
interface Tunnel1
 description VTI-ecvb-lan1
 ip address <redacted-ip> 255.255.255.0
 tunnel source <redacted-ip>
 tunnel mode ipsec ipv4
 tunnel destination <redacted-ip>
 tunnel protection ipsec profile VTI
!
"""
        logging.info("Config being applied on VR6: \n%s" % vr6_config)
        vr6_cmds = ["terminal length 0", "conf t"]
        for line in vr6_config.splitlines():
            vr6_cmds.append(line)
        vr6_cmds.append("end")
        self.config_vr(vrsession, cmd_list=vr6_cmds)

    def config_vr7(self, vrsession):
        vr7_config = """
!
crypto isakmp policy 1
 encr aes
 authentication pre-share
 group 2
 lifetime 21600
crypto isakmp key ecorg address <redacted-ip>
crypto isakmp keepalive 10 10 periodic
crypto isakmp profile ecvb
   keyring default
   self-identity address
   match identity address <redacted-ip> 255.255.255.255
!
crypto ipsec transform-set strong1 esp-aes esp-sha-hmac
 mode tunnel
!
crypto ipsec profile VTI
 set security-association lifetime seconds 21600
 set transform-set strong1
 set pfs group2
 set isakmp-profile ecvb
 responder-only
!
interface Tunnel1
 description VTI-ecvb-wan2
 ip address <redacted-ip> 255.255.255.0
 tunnel source <redacted-ip>
 tunnel mode ipsec ipv4
 tunnel destination <redacted-ip>
 tunnel protection ipsec profile VTI
!
"""
        logging.info("Config being applied on VR7: \n%s" % vr7_config)
        vr7_cmds = ["terminal length 0", "conf t"]
        for line in vr7_config.splitlines():
            vr7_cmds.append(line)
        vr7_cmds.append("end")
        self.config_vr(vrsession, cmd_list=vr7_cmds)

    def config_vr8(self, vrsession):
        vr8_config = """
!
crypto isakmp policy 1
 encr aes
 authentication pre-share
 group 2
 lifetime 21600
crypto isakmp key ecorg address <redacted-ip>
crypto isakmp keepalive 10 10 periodic
crypto isakmp profile ecvb
   keyring default
   self-identity address
   match identity address <redacted-ip> 255.255.255.255
!
crypto ipsec transform-set strong1 esp-aes esp-sha-hmac
 mode tunnel
!
crypto ipsec profile VTI
 set security-association lifetime seconds 21600
 set transform-set strong1
 set pfs group2
 set isakmp-profile ecvb
 responder-only
!
!
interface Loopback0
 ip address <redacted-ip> 255.255.255.255
!
interface Tunnel1
 ip address <redacted-ip> 255.255.255.0
 tunnel source <redacted-ip>
 tunnel mode ipsec ipv4
 tunnel destination <redacted-ip>
 tunnel protection ipsec profile VTI
!
"""
        logging.info("Config being applied on VR8: \n%s" % vr8_config)
        vr8_cmds = ["terminal length 0", "conf t"]
        for line in vr8_config.splitlines():
            vr8_cmds.append(line)
        vr8_cmds.append("end")
        self.config_vr(vrsession, cmd_list=vr8_cmds)

    def config_vr10(self, vrsession):
        vr10_config = """
!
crypto isakmp policy 1
 encr aes
 authentication pre-share
 group 2
 lifetime 21600
crypto isakmp key ecorg address <redacted-ip>
crypto isakmp keepalive 10 10 periodic
crypto isakmp profile ecvb-1
   keyring default
   self-identity address
   match identity address <redacted-ip> 255.255.255.255
!
crypto ipsec transform-set strong1 esp-aes esp-sha-hmac
 mode tunnel
!
crypto ipsec profile VTI
 set security-association lifetime seconds 21600
 set transform-set strong1
 set pfs group2
 set isakmp-profile ecvb-1
 responder-only
!
interface Tunnel1
 description VTI-ecvb-wan0
 ip address <redacted-ip> 255.255.255.0
 tunnel source <redacted-ip>
 tunnel mode ipsec ipv4
 tunnel destination <redacted-ip>
 tunnel protection ipsec profile VTI
!
ip route <redacted-ip> 255.255.255.255 <redacted-ip>
!
"""
        logging.info("Config being applied on vr10: \n%s" % vr10_config)
        vr10_cmds = ["terminal length 0", "conf t"]
        for line in vr10_config.splitlines():
            vr10_cmds.append(line)
        vr10_cmds.append("end")
        self.config_vr(vrsession, cmd_list=vr10_cmds)
