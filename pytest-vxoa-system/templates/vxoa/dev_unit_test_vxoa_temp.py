import lab_credentials
from api.common.apmgm_dependency import *
from api.common.gms_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from testsuites.system.common.system_helpers import FlowsHelpers
from testsuites.system.common.system_helpers import DhcpHelpers
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
import ipaddress
import re
import copy
import time
from retry import retry
import threading

class DevUnittestVxoaTemp(SystemVxoaVRFTemp, DhcpHelpers, FlowsHelpers, unittest.TestCase):
    """
    Steps of this template:
    1. Clean overlay related configuration
    2. Configure HA if not
    3. Configure internal subnet
    4. Create overlay and apply, verify related tunnels created
    5. Send traffic on tgb to tga, Check traffic is right
    6. Send PT traffic on tga, Check traffic is right
    7. Clean all configuration
    author: ytan
    """
    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.step.genStep("Started Initial setup")
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tb_components = ApMgmGlobals.getTestbed().testbed['components']
        self.allspsessions = []
        self.spsession = {}
        self.gmsrest = GmsRest()
        self.sps = ApMgmGlobals.getallAppliance()
        for sp in self.sps:
            app_sess = ApplianceSession(sp)
            self.allspsessions.append(app_sess)
            self.spsession[sp['name']] = app_sess
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.tgs_name = ["npadala-tga", "npadala-tgb"]
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.all_src_sess = []
        self.all_dst_sess = []
        self.src_sess1 = self.tgs[0]['tgsess']
        self.all_src_sess.append(self.src_sess1)
        self.src_ip1 = self.tb_params['TG1_DPIP']
        self.dst_sess1 = self.tgs[1]['tgsess']
        self.all_dst_sess.append(self.dst_sess1)
        self.dst_ip1 = self.tb_params['TG2_DPIP']
        self.flow_index = 0
        self.flow_count = 1
        self.init()  # Testcase specific init will override this
        self.step.genInfo("Completed Initial setup")


    def addAclPolicy(self, sp, acl_name=None, priority=None, data=None, permit=True):
        self.step.genInfo("Add acl policy")
        nepk_id = self.getNepkId(sp)
        acl_policies = self.getAclPolicy(sp)
        rule = {}
        for key, val in list(data.items()):
            rule[key] = val
        rule['comment'] = "Added by ACL group automation"
        rule['permit'] = permit
        new_entry = {
                acl_name: {
                    "entry": {
                        priority: rule
                    }
                }
            }
        data1 = {}
        data1["options"] = {"merge": False, "delDependent": True}
        if not acl_policies:
            data1["data"] = new_entry
        else:
            acl_policies.update(new_entry)
            data1["data"] = acl_policies
        resp = postGmsRestSession(GmsRestURL.GMS_ACL_POST % nepk_id, data1)
        time.sleep(10)
        return resp

    def updateAclPolicy(self, sp, acl_name=None, priority=None, data=None):
        self.step.genInfo("Update ACL rule")
        nepk_id = self.getNepkId(sp)
        acl_policies = self.getAclPolicy(sp)
        cur_acl = copy.deepcopy(acl_policies[acl_name]['entry'][priority])
        cur_acl.update(data)
        acl_policies[acl_name]['entry'][priority].update(cur_acl)
        data1 = {}
        data1['data'] = acl_policies
        data1['options'] = {"merge": False, "delDependent": True}
        resp = postGmsRestSession(GmsRestURL.GMS_ACL_POST % nepk_id, data1)
        self.step.genInfo("Updated ACL rule")
        time.sleep(10)
        return resp

    def deleteAclPolicy(self, sp, acl_name):
        self.step.genInfo("Delete acl policy")
        nepk_id = self.getNepkId(sp)
        acl_policies = self.getAclPolicy(sp)
        if acl_name in acl_policies:
            del acl_policies[acl_name]
        data1 = {}
        data1['data'] = acl_policies
        data1['options'] = {"merge": False, "delDependent": True}
        resp = postGmsRestSession(GmsRestURL.GMS_ACL_POST % nepk_id, data1)
        time.sleep(10)
        return resp

    def addRoutePolicy(self, sp, priority=1111, acl_name='ACL1', auto_mod='overlay', down_action='pass-through'):
        self.step.genInfo("Add route policy")
        nepk_id = self.getNepkId(sp)
        cur_maps = getGmsRestSession(GmsRestURL.GMS_ROUTE_POLICY_GET % nepk_id)
        new_rule = copy.deepcopy(cur_maps['data']['map1']['prio']['65535'])
        new_rule['set']['0']['auto_mod'] = '{}'.format(auto_mod)
        new_rule['set']['0']['auto_overlay'] = 1
        new_rule['set']['0']['auto_ena'] = True
        new_rule['set']['0']['passthru_ena'] = False
        new_rule['set']['0']['passthru_shape_ena'] = True
        new_rule['set']['0']['drop_ena'] = False
        new_rule['set']['0']['down_action'] = '{}'.format(down_action)
        new_rule['self'] = priority
        new_rule['gms_marked'] = True
        new_rule['match']['0']['acl'] = '{}'.format(acl_name)
        new_rule['comment'] = 'Added by acl group automation'
        cur_maps['data']['map1']['prio'].update({'{}'.format(priority): new_rule})
        #appliancePostBySp(RestURL.ROUTE_MAPS, cur_maps, sp)
        resp = postGmsRestSession(GmsRestURL.GMS_ROUTE_POLICY_POST % nepk_id, cur_maps)
        self.step.genInfo("Added route-map")
        time.sleep(10)
        return resp

    def deleteRoutePolicy(self, sp, priority):
        self.step.genInfo("Delete route policy")
        nepk_id = self.getNepkId(sp)
        cur_maps = getGmsRestSession(GmsRestURL.GMS_ROUTE_POLICY_GET % nepk_id)
        cur_maps['data']['map1']['prio'].pop('{}'.format(priority))
        resp = postGmsRestSession(GmsRestURL.GMS_ROUTE_POLICY_POST % nepk_id, cur_maps)
        self.step.genInfo("Deleted route policy")
        time.sleep(10)
        return resp

    def after(self):
        pass

    def verifyRoutes(self, appliance, segmentid, expected_data, nEntries=-1, learned_ospf=False, learned_bgp=False, allEntries=False):

        subnetdata = applianceGetByIndex(RestURL.VRF_SUBNETS3_ALL % segmentid, appliance)
        entries = subnetdata['subnets']['entries']
        is_present = False
        new_entries = []

        if learned_bgp and learned_ospf:
            for entry in entries:
                if entry['state']['learned_ospf'] or entry['state']['learned_bgp']:
                    new_entries.append(entry)
        elif learned_ospf:
            for entry in entries:
                if entry['state']['learned_ospf']:
                    new_entries.append(entry)
        elif learned_bgp:
            for entry in entries:
                if entry['state']['learned_bgp']:
                    new_entries.append(entry)
        else:
            new_entries = entries

        for data in expected_data:
            for entry in new_entries:
                for key in list(data.keys()):
                    if data[key] == str(entry['state'][str(key)]):
                        continue
                    else:
                        if allEntries:
                            self.step.genStep('expected data entry : %s is not present in entry %s' % (data, entry))
                            return False
                        break
                else:
                    self.step.genStep('expected data entry : %s is present' % data)
                    is_present = True
            if not is_present:
                self.step.genStep('expected data entry : %s is not present' % data)
                self.step.genStep('actual data : %s' % entries)
                return False

        if nEntries != -1:
            if len(new_entries) == nEntries:
                return True
            else:
                self.step.genStep('expected Number of entries : %s actual entries %s are not present' % (nEntries, len(entries)))
                return False
        else:
            return True

    def addRouteMap(self, routemap, appliance, segment_id):

        subshare_out_maps = applianceGetByIndex(RestURL.ROUTE_REDIST_MAP_SS_OUT, appliance)
        subshare_out_maps.update(routemap)
        appliancePostByIndex(RestURL.ROUTE_REDIST_MAP_SS_OUT, subshare_out_maps, appliance)
        system = applianceGetByIndex(RestURL.SYSTEM, appliance)
        system['auto_subnet']['vrf'][str(segment_id)]['rtmap_to_subshare'] = list(routemap.keys())[0]
        appliancePostByIndex(RestURL.SYSTEM, system, appliance)
        time.sleep(60)

    def validate_bgp_route_command(self, appliance_session, segment_id, neighbor, bgp_command, route_ip, is_routepresent=False):

        cmd = 'sh bgp segment %s neighbor %s %s' % (segment_id, neighbor, bgp_command)
        routes = appliance_session.execute(cmd)
        if is_routepresent:
            self.step.genStep('check the route %s is present in %s routes' % (route_ip, bgp_command))
            assert_true(route_ip in routes, 'Route is not present in advertised routes')
        else:
            self.step.genStep('check the route %s not present in %s routes' % (route_ip, bgp_command))
            assert_true(route_ip not in routes, 'Route is present in advertised routes')

    def addStaticRoute(self, appliance_session, static_ip, segment_name):

        self.step.genStep("Add a static route %s on %s segment" % (static_ip, segment_name))
        appliance_session.execute("subnet %s segment %s" % (static_ip, segment_name))
        time.sleep(10)

    def restoreStaticRoute(self, appliance_session, static_ip, segment_name):
        self.step.genStep("Restore static route %s on %s segment" % (static_ip, segment_name))
        appliance_session.execute("no subnet %s segment %s" % (static_ip, segment_name))
        time.sleep(10)

    def validate_route_on_vr(self, vr_session, route_ip, is_routepresent=False):

        cmds = ['terminal length 0', 'sh ip bgp']
        for cmd in cmds:
            routes = vr_session.execute(cmd)

        if is_routepresent:
            self.step.genStep('check the route %s is present in VR %s routes' % (route_ip, routes))
            assert_true(route_ip in routes, 'Route is not present VR')
        else:
            self.step.genStep('check the route %s not present in VR %s routes' % (route_ip, routes))
            assert_true(route_ip not in routes, 'Route is present in VR')

    def addStaticRouteOnVR(self, vr_session, static_route, subnet_mask, nexthop, tag=None):

        self.step.genStep("Add static route %s %s %s %s" % (static_route, subnet_mask, nexthop, tag))
        if tag:
            cmds = ['conf t','ip route %s %s %s tag %s' % (static_route, subnet_mask, nexthop, tag)]
        else:
            cmds = ['conf t', 'ip route %s %s %s' % (static_route, subnet_mask, nexthop)]
        for cmd in cmds:
            vr_session.execute(cmd)
        time.sleep(10)

    def restoreStaticRouteOnVR(self, vr_session, static_route, subnet_mask, nexthop):

        self.step.genStep("Restore static route %s %s %s" % (static_route, subnet_mask, nexthop))
        cmds = ['conf t', 'no ip route %s %s %s' % (static_route, subnet_mask, nexthop)]
        for cmd in cmds:
            vr_session.execute(cmd)
        time.sleep(10)

    def deleteOspfInterface(self, sp, segment='Default', interfaces=[]):
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_CONFIG_INTF % segment_id, sp)
        if not rest_data:
            self.step.genInfo('No interfaces present.')
            return
        if interfaces:
            self.step.genStep('Deleting the OSPF interfaces "%s" on the %s segment on the appliance %s.' % (interfaces, segment, sp['name']))
            for interface in interfaces:
                rest_data.pop(interface, None)
        else:
            self.step.genStep('Deleting all the OSPF interfaces on the %s segment on the appliance %s.' % (segment, sp['name']))
            rest_data = {}
        appliancePostBySp(RestURL.VRF_OSPF_CONFIG_INTF % segment_id, rest_data, sp)


    def configBgp(self, sp, segment='Default', asn=100, rtr_id=(lab_credentials.get('ip_0013')), graceful_restart=False, max_restart_time=120, stale_path_time=150, as_path_propagate=False, enable_gms_marked=False):
        self.step.genStep('Configuring BGP on the %s segment on the appliance %s.' % (segment, sp['name']))
        rest_data = {
                    "asn": asn,
                    "enable": True,
                    "enable_gms_marked": enable_gms_marked,
                    "graceful_restart_en": graceful_restart,
                    "log_nbr_msgs": True,
                    "max_restart_time": max_restart_time,
                    "remote_as_path_advertise": as_path_propagate,
                    "rtr_id": rtr_id,
                    "stale_path_time": stale_path_time
                    }
        segment_id = self.get_segment_id(segment)
        appliancePostBySp(RestURL.VRF_BGP_CONFIG % segment_id, rest_data, sp)

    def addBgpPeer(self, sp, segment='Default', peer_ip=None, local_interface='any', peer_asn=None, peer_type='Branch', enable=True, next_hop_self=False, rtmap_inbound='default_rtmap_bgp_inbound_br',
                       rtmap_outbound='default_rtmap_bgp_outbound_br', keep_alive_timer=30, hold_timer=90, md5_passwd='', export_map=4294967295, gms_marked=False, import_rtes=True, in_med=0):
        self.step.genStep('Adding BGP peer %s on the %s segment on the appliance %s.' % (peer_ip, segment, sp['name']))
        segment_id = self.get_segment_id(segment)
        rest_data = applianceGetBySp(RestURL.VRF_BGP_CONFIG_NEIGHBOR % segment_id, sp)
        new_peer_data = {
                            "self": peer_ip,
                            "bfd_desired": False,
                            "evpn": False,
                            "as_override": False,
                            "store_received_routes": False,
                            "enable": enable,
                            #"export_map": export_map,
                            "gms_marked": gms_marked,
                            "hold": hold_timer,
                            #"import_rtes": import_rtes,
                            #"in_med": in_med,
                            "ka": keep_alive_timer,
                            "lcl_interface": local_interface,
                            "next_hop_self": next_hop_self,
                            "password": md5_passwd,
                            "remote_as": peer_asn,
                            "rtmap_inbound": rtmap_inbound,
                            "rtmap_outbound": rtmap_outbound,
                            "type": peer_type
                           }
        rest_data[peer_ip] = new_peer_data
        appliancePostBySp(RestURL.VRF_BGP_CONFIG_NEIGHBOR % segment_id, rest_data, sp)

    def disableBgp(self, sp, segment='Default', delete_peers=True):
        self.step.genStep('Disabling BGP on the %s segment on the appliance %s.' % (segment, sp['name']))
        segment_id = str(self.get_segment_id(segment))
        if delete_peers:
            self.deleteBgpPeers(sp, segment)
        bgp_rest_data = applianceGetBySp(RestURL.VRF_BGP_CONFIG % segment_id, sp)
        bgp_rest_data['enable'] = False
        appliancePostBySp(RestURL.VRF_BGP_CONFIG % segment_id, bgp_rest_data, sp)

    def isBgpPeersStateEstablished(self, sp, segment='Default', peers=[], time_out=180):
        self.step.genStep('Check the BGP peer "%s" state is established or not on the %s segment on the appliance %s.' % (peers, segment, sp['name']))
        peer_cnt = len(peers)
        established_state = False
        exp_result = ['Established']*peer_cnt
        t = 0
        while t <= time_out:
            act_result = self.getBgpPeersState(sp, segment, peers)
            if exp_result == act_result:
                established_state = True
                break
            else:
                time.sleep(10)
                t += 10
        return established_state

    def getBgpPeersState(self, sp, segment='Default', peers=[]):
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_BGP_STATE % segment_id, sp)
        self.step.genStep('Get the peer "%s" state on the %s segment on the appliance %s.' % (peers, segment, sp['name']))
        peers_state = []
        if 'neighbor' in list(rest_data.keys()):
            neighbors = [x for x in rest_data['neighbor']['neighborState'] if x['peer_ip'] in peers]
            peers_state = [x['peer_state_str'] for x in neighbors]
        return peers_state

    def deleteBgpPeers(self, sp, segment='Default', peers=[]):
        segment_id = self.get_segment_id(segment)
        rest_data = applianceGetBySp(RestURL.VRF_BGP_CONFIG_NEIGHBOR % segment_id, sp)
        if peers:
            self.step.genStep('Deleting the BGP peers %s on the %s segment on the appliance %s.' % (peers, segment, sp['name']))
            for peer in peers:
                rest_data.pop(peer, None)
        else:
            self.step.genStep('Deleting all the BGP peers on the %s segment on the appliance %s.' % (segment, sp['name']))
            rest_data = {}
        appliancePostBySp(RestURL.VRF_BGP_CONFIG_NEIGHBOR % segment_id, rest_data, sp)

    def configBgpOnVR(self, vr, neighbor, vr_asn=100, remote_as=100, redistribute=['connected', 'static'], password=''):
        self.step.genStep("Configure bgp on the VR: %s" % vr['name'])
        vr_session = vr['vr_sess']
        vr_bgp_as = getVRBGPAS(vr_session)
        vr_session.execute("")
        vr_session.execute("conf t")
        if vr_bgp_as != vr_asn:
            vr_session.execute("no router bgp %s" % vr_bgp_as)
        else:
            vr_session.execute("no router bgp %s" % vr_asn)
        vr_session.execute("router bgp %s" % vr_asn)
        vr_session.execute("neighbor %s remote-as %s" % (neighbor, remote_as))
        if password != '':
            vr_session.execute("enable password %s" % password)
            vr_session.execute("neighbor %s password %s" % (neighbor, password))
        for item in redistribute:
            vr_session.execute("redistribute %s" % item)
        vr_session.execute("bgp log-neighbor-changes")
        vr_session.execute("ip bgp-community new-format")
        vr_session.execute("end")
        vr_session.execute("write mem")
        time.sleep(5)

    def removeOspfBGPOnVRs(self, vrs, rm_type='both'):
        for vr in vrs:
            removeVRBGPOSPF(vr['vr_sess'], rm_type=rm_type)

    def disableOspf(self, sp, segment='Default', del_areas_intf=True):
        if del_areas_intf:
            self.deleteOspfInterface(sp, segment)
            self.deleteAreas(sp, segment)
        segment_id = self.get_segment_id(segment)
        self.step.genStep('Disable OSPF on the %s segment on the appliance %s.' % (segment, sp['name']))
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_CONFIG_SYSTEM % segment_id, sp)
        rest_data['enable'] = False
        rest_data['routerId'] = ('0.0.0.0')
        appliancePostBySp(RestURL.VRF_OSPF_CONFIG_SYSTEM % segment_id, rest_data, sp)


    def run_dhcp_server_scenario(self,interface="lan0"):
        """Appliance acts as DHCP server, TG as client."""
        self.dhcp_client = self.tgs[0]
        self.dhcpserverip = self.sp0_lan0_ip

        self.setupDHCPServerOnAppliance(
            json_data=self.json_data,
            interfaceNO=self.laninterfaceNo[0],
            gw=self.sp0_lan0_ip,
            rangeStart=self.rangeStart,
            rangeEnd=self.rangeEnd,
            lease=self.lease,
            appliance_post=False,
            nepk=self.nepk_list[0],
        )
        time.sleep(20)
        self.verify_dhcp_server_process(self.spsessions[0], interface=interface)
        self.verify_dhcp_assignment(
            tg=self.dhcp_client,
            mac=self.client1_mac,
            interface=self.interfaceName,
            server_ip=self.sp0_lan0_ip,
        )

        postGmsRestSession(
            GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.nepk_list[0],
            self.orig_deploymentjson,
        )
        time.sleep(10)
        self.step.genInfo("DHCP Server scenario verified successfully.")

    def verify_dhcp_server_process(self, session, interface):
        """Check if DHCP server process is running."""
        applianceCliToShell(session)
        response = session.execute("ps -ef | grep dhcpd")
        applianceShellToCli(session)
        expected_cmd = f"/usr/sbin/dhcpd -d -lf /var/opt/tms/dhcpd/dhcpd.leases {interface}"
        assert_true(expected_cmd in response, "DHCP server process not found!")

    def run_dhcp_client_scenario(self):
        """Wanem as DHCP server, Appliance WAN as DHCP client."""
        self.dhcpserver = self.wanem_sess
        self.dhcpserverip = self.wanem_to_sp0
        self.dhcpclient_subnet = self.sp0_wan0_ip

        self.dhcpserver.execute("service dhcpd start")
        self.setupDHCPServerOnTGorWanem(self.dhcpserver, self.dhcpserverip, self.dhcpclient_subnet)

        self.writeDHCPLogOnClient(self.spsessions[0])
        self.enableDHCP(self.spsessions[0], self.sps[0], self.client_interface)
        time.sleep(30)

        self.dhcp_ecv_wan0_ip = self.verifyIPAllocation(self.spsessions[0], self.client_interface, self.dhcpclient_subnet)

        # Restart server and verify client retains IP
        self.dhcpserver.execute("service dhcpd restart")
        log = self.saveDHCPLogOnClient(self.spsessions[0])
        self.step.genStep("Verify DHCP client request and offer in log.")
        assert_true(f"DHCPREQUEST for {self.dhcp_ecv_wan0_ip} on {self.client_interface} to 255.255.255.255 port 67" in log)

        assert_equal(
            self.verifyIPAllocation(self.spsessions[0], self.client_interface, self.dhcpclient_subnet),
            self.dhcp_ecv_wan0_ip,
            "DHCP client did not retain the same IP after server restart."
        )

        self.dhcpserver.execute("service dhcpd stop")
        postGmsRestSession(
            GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.nepk_list[0],
            self.orig_deploymentjson,
        )
        time.sleep(10)
        self.step.genInfo("DHCP Client scenario verified successfully.")

    def run_dhcp_relay_scenario(self):
        """Appliance as DHCP relay, TG as client, Wanem as DHCP server."""
        self.relay_interface = ["lan0", "lan1"]
        self.dhcpserverip = self.wanem_to_sp0
        self.dhcprelayip = self.sp0_lan0_ip
        self.dhcpclient_subnet = self.tga_eth1
        self.dep_info = {"lan0": self.dhcpserverip}

        json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])

        self.dhcpserver.execute("service dhcpd start")
        self.setupDHCPServerOnTGorWanem(self.dhcpserver, self.dhcpserverip, self.dhcpclient_subnet)

        self.setupDHCPRelay(json_data, interface=self.dep_info, appliance=self.sps[0])
        time.sleep(20)
        self.verifyDHCPRelayConfigInAppliance(self.spsessions[0])

        self.dhcpRelayVerification(
            self.client2_mac,
            self.interfaceName,
            self.dhcpserverip,
            self.dhcprelayip
        )

        self.dhcpserver.execute("service dhcpd stop")
        postGmsRestSession(
            GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.nepk_list[0],
            self.orig_deploymentjson,
        )
        time.sleep(10)
        self.step.genInfo("DHCP Relay scenario verified successfully.")

    def writeDHCPLogOnClient(self, sess):
        """Start listening DHCP log on client"""
        self.step.genStep("Listen current DHCP log on client")
        applianceCliToShell(sess)
        # sess.execute("nohup tail -n 150 -f /var/log/messages|grep -i dhclient > %s &" % self.dhclient_log) #-n 40 with -n 80
        sess.execute("nohup tail -n 40 -f /var/log/messages|grep -i dhcp > %s &" % self.dhclient_log)
        applianceShellToCli(sess)

    def saveDHCPLogOnClient(self, sess):
        """Save and return DHCP log on client"""
        self.step.genStep("Save DHCP log on client")
        applianceCliToShell(sess)
        sess.execute("killall -9 tail")
        log = sess.execute("cat %s" % self.dhclient_log)
        self.step.genInfo(log)
        sess.execute("rm -f %s" % self.dhclient_log)
        applianceShellToCli(sess)
        return log

    def getIntfIP(self, sess, intf, cli_type='spcli'):
        """
        Retrieves the IP address of a specified interface from a session object.
        Depending on the cli_type, it executes the appropriate command to fetch interface details and parses the IP address.
        Args:
            sess: Session object to execute commands.
            intf: Interface name (e\.g\., 'wan0', 'lan0').
            cli_type: Type of CLI ('spcli' for appliance, otherwise uses 'ifconfig').
        Returns:
            str: The IP address of the specified interface.
        """
        self.step.genInfo("Get %s interface IP" % intf)
        if cli_type == "spcli":
            intf_detail = sess.execute('show interface %s brief' % intf)
            intf_ip = re.search('[IP | IPv4] address:\s+(\d+.\d+.\d+.\d+)', intf_detail).group(1)
        else:
            intf_detail = sess.execute('ifconfig %s' % intf)
            intf_ip = re.search('inet\s+(\d+.\d+.\d+.\d+)\s+netmask', intf_detail).group(1)
        return intf_ip

    def dhcpRelayVerification(self, client_mac, interface, server, relay, port=67, sp=None):
        """
        Verifies DHCP relay functionality by initiating a DHCP test from the client side.
        This function is intended to be called within a thread:
          - Initiates dhtest from the client.
          - Verifies the DHCP test response.
          - Checks the DHCP relay flow in the appliance.
        """
        if isinstance(client_mac, (list, tuple)):
            mac_list = client_mac
        else:
            mac_list = [client_mac]
        if sp is None:
            sp = self.sps[0]
        for mac in mac_list:
            self.verify_dhcp_assignment(tg=self.dhcp_client, mac=mac, interface=interface,
                                        server_ip=server, relay_ip=relay)
            self.verifyDhcpFlow(relay, server, port1=port, port2=port, sp=sp, appExp=self.app_Exp)

    def verifyDhcpFlow(self, src_ip, dst_ip, port1, port2, sp, appExp=''):
        """
        Verifies the DHCP flow between source and destination IPs on specified ports for a given appliance.
        Checks if the expected application (e\.g\., Bootp-dhcp) is present in the flow.
        Args:
            src_ip: Source IP address.
            dst_ip: Destination IP address.
            port1: Source port.
            port2: Destination port.
            sp: Appliance object.
            appExp: Expected application name in the flow.
        Returns:
            None
        """
        if not hasattr(self, 'flow_flag'):
            self.flow_flag = 0

        try:
            detailInfo1 = self.getDhcpFlowDetailRest(src_ip, dst_ip, port1, port2, sp)
            appCurr = detailInfo1["General"]["Route"].get("Application", "")
            self.step.genInfo(f'General-Route-Application: {appCurr}')

            if appExp and appExp in appCurr:
                return True
            return False

        except Exception as e:
            if self.flow_flag >= 10:
                raise AssertionError(e)
            else:
                self.flow_flag += 1
                time.sleep(10)
                return self.verifyDhcpFlow(src_ip, dst_ip, port1, port2, sp, appExp)

    def getDhcpFlowDetailRest(self, src_ip, dst_ip, port1, port2, sp):
        """
        Retrieves detailed flow information between specified source and destination IPs and ports from the appliance REST API.
        Parses the returned data into a structured dictionary format.
        """
        self.step.genStep(
            "Get flow details(src: %s, dst: %s, port1: %s, port2:%s)." % (src_ip, dst_ip, port1, port2))
        flows = applianceGetBySp(RestURL.FLOWS, sp)['flows']
        self.step.genInfo("Flows:%s" % flows)
        flow = \
            [x for x in flows if
             sorted([port1, port2]) == sorted([x[10], x[17]]) and sorted([src_ip, dst_ip]) == sorted(
                 [x[9], x[16]])][0]
        details = {}
        raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), sp)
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
        self.step.genInfo("Flow Detail Rest info: %s" % details)
        return details

    def getAllApplianceID(self, sps):
        """
            Returns a list of appliance IDs corresponding to the provided sps list.
            Matches each appliance's management IP with the IPs in the GMS REST session data.
        """
        ids = []
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        for sp in sps:
            mgmt_ip = sp['mgmt_addr']
            for app in appliances:
                if mgmt_ip == app['IP']:
                    ids.append(app['id'])
                    break
        nepk_list = ids
        self.step.genInfo("Appliance Nepk ids are {}.".format(nepk_list))
        return nepk_list

    @retry(Exception, delay=15, tries=10)
    def verify_dhcp_assignment(self, tg, mac, interface, server_ip, **kwargs):
        """
        Sends a DHCP client request using dhtest and verifies the response.
        Args:
            tg: TG session info.
            mac: MAC address.
            interface: Network interface.
            server_ip: Expected DHCP server IP.
            expected_ip (optional): Expected static IP.
            host_name (optional): Host name.

        Returns:
            str: Offered IP address.

        Raises:
            Exception if DHCP offer or server IP not found, or static IP verification fails.
        """
        expected_ip = kwargs.get("expected_ip", "")
        host_name = kwargs.get("host_name", "")
        tg['tgsess'].execute('clear')
        tg['tgsess'].execute('cd /root/dhtest-master/')
        if host_name == "":
            response = tg['tgsess'].execute("./dhtest -m {} -i {} -T 5 -V".format(mac, interface))
        else:
            response = tg['tgsess'].execute("./dhtest -h {} -m {} -i {} -T 5 -V".format(host_name, mac, interface))
        tg['tgsess'].execute('killall dhtest')
        if "DHCP offer received" not in response:
            raise Exception("DHCP offer not received.")
        if "DHCP server  - {}".format(str(server_ip)) not in response:
            raise Exception("DHCP server -{} is not found in response".format(server_ip))
        received_ip = re.search("DHCP offered IP from server - (\d+\.\d+\.\d+\.\d+)", response).group(1)
        self.step.genInfo("DHCP assignment verification successful for the server {}. \n "
                          "DHCP offered IP is: {}".format(server_ip, received_ip))
        if expected_ip != "":
            if received_ip == expected_ip:
                self.step.genInfo("Static IP assignment verification success")
            else:
                raise Exception("Static IP assignment verification failed")
        return received_ip

    def verifyIPAllocation(self, sess, interface, ipaddr):
        """
        Attempts to retrieve the DHCP IP address assigned to the specified interface.
        Repeats up to 10 times, waiting 5 seconds between attempts, until an IP is found.
        Asserts that the assigned IP is within the expected subnet.
        Returns the DHCP IP address as a string.
        """
        dhcp_ip = ""
        for i in range(10):
            response = sess.execute("show interface %s" % interface, timeout=60)
            dhcp_ips = re.findall(r'(?:IP|IPv4) address:\s+(\S+)', response)
            if len(dhcp_ips) > 0:
                dhcp_ip = dhcp_ips[0]
                break
            else:
                time.sleep(5)
        # if specify mac with a static ip, then assert equal, else assert in valid range
        # assert_true(ipaddr == dhcp_ip)
        subnet = re.findall(r'.*\.', ipaddr)[0] + '0'
        assert_true(ipaddress.ip_address(str(dhcp_ip)) in ipaddress.ip_network(str(subnet + '/24')))
        return dhcp_ip

    def setupDHCPServerOnTGorWanem(self, sess, ip_addr1, ip_addr2):
        """
        Sets up a DHCP server on TG or Wanem with two possible IP pools if the provided IPs are in different subnets.
        Generates the DHCP configuration file content based on the given IP addresses, DNS, NTP, and lease parameters.
        Applies the configuration and restarts the DHCP service.
        Args:
            sess: Session object to execute commands.
            ip_addr1: First IP address for DHCP pool.
            ip_addr2: Second IP address for DHCP pool.
        """
        self.step.genStep("Setup DHCP server and start dhcpd service.")
        dhcpConfiguration = self.getDhcpConfigurationFromIp(ip_addr1, startIp=30, endIp=100, dns=(lab_credentials.get('ip_0385')),
                                                            ntp=(lab_credentials.get('ip_0527')))
        prefix1 = re.findall(r'.*\.', ip_addr1)[0]
        subnet1 = '%s0' % prefix1
        range1_from = '%s10' % prefix1
        range1_to = '%s100' % prefix1
        broadcast_address1 = '%s255' % prefix1
        router1 = '%s1' % prefix1

        # Only create a second pool if ip_addr1 and ip_addr2 are NOT in the same subnet
        if ipaddress.ip_network(ip_addr1 + '/24', strict=False) != ipaddress.ip_network(ip_addr2 + '/24', strict=False):
            prefix2 = re.findall(r'.*\.', ip_addr2)[0]
            subnet2 = '%s0' % prefix2
            range2_from = '%s10' % prefix2
            range2_to = '%s100' % prefix2
            broadcast_address2 = '%s255' % prefix2
            router2 = '%s1' % prefix2

            configure_content = (
                    "ddns-update-style interim;\n"
                    "ignore client-updates;\n"
                    "subnet %s netmask %s {\n"
                    "range %s %s;\n"
                    "option subnet-mask %s;\n"
                    "option broadcast-address %s;\n"
                    "option routers %s;\n"
                    "option domain-name-servers %s;\n"
                    "option ntp-servers %s;\n"
                    "default-lease-time %s;\n"
                    "max-lease-time %s;\n"
                    "}\n"
                    "subnet %s netmask %s {\n"
                    "range %s %s;\n"
                    "option subnet-mask %s;\n"
                    "option broadcast-address %s;\n"
                    "option routers %s;\n"
                    "option domain-name-servers %s;\n"
                    "option ntp-servers %s;\n"
                    "default-lease-time %s;\n"
                    "max-lease-time %s;\n"
                    "}\n"
                    % (
                        subnet1, dhcpConfiguration['dhcp_netmask'],
                        range1_from, range1_to, dhcpConfiguration['dhcp_subnet_mask'],
                        broadcast_address1, router1,
                        dhcpConfiguration['dhcp_dns'], dhcpConfiguration['dhcp_ntp'],
                        dhcpConfiguration['dhcp_default_lease_time'], dhcpConfiguration['dhcp_max_lease_time'],
                        subnet2, dhcpConfiguration['dhcp_netmask'],
                        range2_from, range2_to, dhcpConfiguration['dhcp_subnet_mask'],
                        broadcast_address2, router2,
                        dhcpConfiguration['dhcp_dns'], dhcpConfiguration['dhcp_ntp'],
                        dhcpConfiguration['dhcp_default_lease_time'], dhcpConfiguration['dhcp_max_lease_time']
                    )
            )
        else:
            configure_content = (
                    "ddns-update-style interim;\n"
                    "ignore client-updates;\n"
                    "subnet %s netmask %s {\n"
                    "range %s %s;\n"
                    "option subnet-mask %s;\n"
                    "option broadcast-address %s;\n"
                    "option routers %s;\n"
                    "option domain-name-servers %s;\n"
                    "option ntp-servers %s;\n"
                    "default-lease-time %s;\n"
                    "max-lease-time %s;\n"
                    "}\n"
                    % (
                        subnet1, dhcpConfiguration['dhcp_netmask'],
                        range1_from, range1_to, dhcpConfiguration['dhcp_subnet_mask'],
                        broadcast_address1, router1,
                        dhcpConfiguration['dhcp_dns'], dhcpConfiguration['dhcp_ntp'],
                        dhcpConfiguration['dhcp_default_lease_time'], dhcpConfiguration['dhcp_max_lease_time']
                    )
            )
        sess.execute("mv -f /etc/dhcp/dhcpd.conf /etc/dhcp/dhcpd.conf.bak")
        sess.execute("echo '%s' > /etc/dhcp/dhcpd.conf" % configure_content)

        self.step.genInfo(configure_content)
        sess.execute("service dhcpd restart")

    def setupDHCPServerOnAppliance(self,sp=None, json_data=None, interfaceNO=0, gw="", rangeStart=30, rangeEnd=40,
                        lease=10, lanVlanId=0, prefix=".0/24", dns=[], ntpd=[], ip_pool_range=[],expect_error = False,
                        static_ip = False, options=[], appliance_post=True, nepk=None):
        """
        Configure dhcp server on lan interface
        :param json_data: Json data of deployment
        :param interfaceNO: 0: lan0, 1:lan1
        :param gw:
        :param lanIp: ip of lan
        :param rangeStart: dhcp ip range start
        :param rangeEnd: dhcp ip range end
        :param lease: lease time in minutes
        :return:
        """
        if ntpd is None:
            ntpd = []
        if lanVlanId != 0:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["vlan"] = str(lanVlanId)
        if sp is None:
            sp = self.sps[0]
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["type"] = "server"
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["gw"] = []
        if self.dns:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["dns"] = self.dns
        else:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["dns"] = []
        if self.ntpd:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ntpd"] = self.ntpd
        else:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ntpd"] = []
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["netbios"] = []
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["netbiosNodeType"] = "B"

        if len(self.host) > 0 and static_ip:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["host"] = {}
            for i in range(len(self.host)):
                json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["host"][self.host[i]] = {
                    "mac": self.staticMac[i], "ip": self.staticIp[i]}
        else:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["host"] = {}

        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"]["dhcpserver"] = []
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"]["option82"] = False
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"]["option82_policy"] = "append"

        if prefix == ".0/24":
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["prefix"] = '.'.join(
                re.split(r'\.', gw)[0:3]) + prefix
        else:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["prefix"] = prefix

        if rangeStart != "":
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ipStart"] = '.'.join(
                re.split(r'\.', gw)[0:3]) + "." + str(rangeStart)
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ipEnd"] = '.'.join(
                re.split(r'\.', gw)[0:3]) + "." + str(rangeEnd)
        else:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ipStart"] = ""
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ipEnd"] = ""

        if self.beyond9030:
            j = 0
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ip_range"] = {}
            for i in ip_pool_range:
                json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ip_range"][j] = {}
                json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ip_range"][j]["start"]  = '.'.join(
                    re.split(r'\.', gw)[0:3]) + "." + str(i[0])
                json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ip_range"][j]["end"] = '.'.join(
                    re.split(r'\.', gw)[0:3]) + "." + str(i[1])
                j = j+1

            if len(options) > 0:
                json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["options"] = {}
                for i in range(len(options)):
                    self.options_id = options[i][0]
                    self.options_value = options[i][3]
                    json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["options"][
                        self.options_id] = self.options_value
            else:
                json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["options"] = {}

        if len(json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["gw"]) == 0:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["gw"].append("")

        if gw != "":
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["gw"][0] = gw
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["maxLease"] = lease
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["defaultLease"] = lease

        if appliance_post:
            validate = appliancePostBySp(RestURL.DEPLOYMENT_VALIDATE, json_data, sp)
        else:
            validate = postGmsRestSession(GmsRestURL.DEPLOYMENT_VALIDATE_NEPK % nepk, json_data)
            self.step.genInfo("%s" % validate)
            assert_true(not validate['err'])

        self.step.genInfo("%s" % validate)
        if expect_error:
            if re.search(r"DHCP server must have at leaset one IP Pool", validate['err']):
                self.step.genInfo('Error Captured- Configure atleast one IP pool')
            elif re.search(r"DHCP server configuration Gateway IP .* is not in the same subnet as interface's IP", validate['err']):
                self.step.genInfo('Error Captured- Gateway IP is not same as interface IP')
            elif re.search(r"DHCP server configuration subnet prefix .* isn't in exact same subnet as interface's IP", validate['err']):
                self.step.genInfo('Error Captured- Configured subnet prefix is not matching with ip pool')
            elif re.search(r"DHCP server configuration must have subnet defined",validate['err']):
                self.step.genInfo('Error Captured- Configure subnet prefix')
            elif re.search(r"DHCP server configuration static host's .* IP address .* must be outside dynamic IP range ", validate['err']):
                self.step.genInfo('Error Captured- Static ip overlaps with DHCP pool')
        else:
            assert_true(not validate['err'])
            if appliance_post:
                ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, sp)
            else:
                ret = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % nepk, json_data)
            self.step.genInfo(ret)

    def setupDHCPRelay(self, json_data, interface, appliance, **kwargs):
        """
        Configures DHCP relay settings in the provided deployment JSON for the specified appliance.
        Allows customization of relay policy, enabling/disabling Option 82, per-segment configuration, and orchestrator mode.
        Updates the JSON structure to set relay and server parameters, including Option 82 sub-options for specific appliance versions.
        Applies the configuration either through the orchestrator or directly to the appliance, and validates the result.
        Args:
            json_data: Deployment JSON data to be modified.
            interface: Dictionary mapping interface names to DHCP server IPs.
            appliance: Appliance session or identifier.
            policy: Option 82 policy (default: "append").
            enabled: Enable Option 82 (default: True).
            per_segment: Enable per-segment server configuration (default: False).
            orchestrator: Apply configuration via orchestrator (default: False).
            nepk: Appliance NEPK ID (optional).
            conf_change: Whether to change configuration (default: True).
        """
        policy = kwargs.get("policy", "append")
        enabled = kwargs.get("enabled", True)
        per_segment = kwargs.get("per_segment", False)
        orchestrator = kwargs.get("orchestrator", False)
        nepk = kwargs.get("nepk")
        conf_change = kwargs.get("conf_change", True)
        self.step.genInfo("Configure DHCP Relay on {}".format(interface))
        if per_segment:
            json_data["sysConfig"]["serverPerSegment"] = True
        else:
            json_data["sysConfig"]["serverPerSegment"] = False
        if conf_change:
            for data in json_data["modeIfs"]:
                if data["ifName"] in interface.keys():
                    val = json_data["modeIfs"].index(data)
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"] = {}
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["type"] = 'relay'
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["relay"] = {}
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["relay"]["dhcpserver"] = [interface[data["ifName"]]]
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["relay"]["option82"] = enabled
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["relay"]["option82_policy"] = policy
                    if self.beyond9500 or self.master:
                        json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["relay"]["opt82SubOpt1"] = True
                        json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["relay"]["opt82SubOpt5"] = True
                        json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["relay"]["opt82SubOpt10"] = True
                        json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["relay"]["opt82SubOpt11"] = True
                        json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["relay"]["opt82SubOpt150"] = False
                        json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["relay"]["opt82SubOpt151"] = True
                        json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["relay"]["opt82SubOpt152"] = True
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["server"] = {}
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["server"]["gw"] = []
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["server"]["prefix"] = ("0.0.0.0/0")
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["server"]["ipStart"] = ("0.0.0.0")
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["server"]["ipEnd"] = ("0.0.0.0")
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["server"]["ip_range"] = {}
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["server"]["ip_range"][0] = {}
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["server"]["ntpd"] = []
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["server"]["netbios"] = []
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["server"]["netbiosNodeType"] = "B"
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["server"]["dns"] = []
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["server"]["dns"] = []
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["server"]["failover"] = False
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["server"]["host"] = {}
                    json_data["modeIfs"][val]["applianceIPs"][0]["dhcpd"]["server"]["options"] = {}

        self.step.genInfo(json_data)
        if orchestrator:
            self.step.genStep("Configuring DHCP relay through orchestrator.")
            ret = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % nepk, json_data)
            self.step.genInfo(ret)
        else:
            self.step.genStep("Configuring DHCP relay from appliance.")
            validate = appliancePostBySp(RestURL.DEPLOYMENT_VALIDATE, json_data, appliance)
            self.step.genInfo("%s" % validate)
            assert_true(not validate['err'])
            self.step.genInfo(json_data)
            ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, appliance)
            self.step.genInfo(ret)

    def verifyDHCPRelayConfigInAppliance(self, sp):
        """
        Verifies that DHCP Relay is enabled on the appliance.

        Steps:
        - Switches CLI to shell mode.
        - Waits for relay process to start.
        - Checks for the dhcrelay process.
        - Logs the process output.
        - Switches CLI back to normal mode.
        """
        self.step.genStep("Verify that DHCP Relay is enabled on the appliance successfully")
        applianceCliToShell(sp)
        time.sleep(10)
        response = sp.execute("ps -ef | grep dhcrelay")
        self.step.genInfo(response)
        applianceShellToCli(sp)

    def releaseAllDhcpIP(self):
        self.step.genStep("Release DHCP MAC address")
        self.dhcp_client['tgsess'].execute('cd /root/dhtest-master/')
        self.dhcp_client['tgsess'].execute("./release_all_dhcp_ip.sh")

    def verifyTunnelsUpCount(self, sp, expected_tunnels, mode='ipsec_udp', port=None):
        self.step.genStep("Verify expected tunnels up count: {}".format(expected_tunnels))
        for index in range(30):
            self.step.genInfo("Loop [{}]".format(index))
            tunnel_ids = applianceGetBySp(RestURL.TUNNELALLIDS, sp)
            tunnels = list(filter(lambda x: x.startswith("tunnel_"), tunnel_ids))
            if len(tunnels) == expected_tunnels:
                tun_up = appliancePostBySp(RestURL.GETSTATEMULTIPLETUNNELS, tunnels, sp)
                count1 = 0
                for i in tun_up.values():
                    if 'Up' in i['oper']:
                        count1 += 1
                if count1 == expected_tunnels:
                    tun_ipsec = appliancePostBySp(RestURL.GETMULTIPLETUNNELS, tunnels, sp)
                    count2 = 0
                    count3 = 0
                    for i in tun_ipsec.values():
                        if mode == i['mode']:
                            if port:
                                if str(port) == i['ipsec_udp_dport'] == i['ipsec_udp_sport']:
                                    count2 += 1
                            else:
                                count2 += 1
                        elif 'ipsec' == i['mode']:
                            count3 += 1
                    if count2 == expected_tunnels:
                        self.step.genInfo(tun_up)
                        break
                    if count3 > 0:
                        assert_equal(count3, 0,
                                     "IPsec tunnels create, change tunnel setting to create ipsec udp tunnels")
            time.sleep(20)
        if count2 == expected_tunnels:
            self.step.genInfo("Tunnels expected: %s, actual: %s" % (expected_tunnels, len(tun_ipsec)))
            return tunnels
        else:
            self.step.genInfo("Tunnels expected: %s, actual: %s" % (expected_tunnels, len(tun_ipsec)))


    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.after()
            self.abortTraffic()
            self.resetFlows()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

