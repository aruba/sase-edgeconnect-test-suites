import lab_credentials
import time
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
import re
from retry import retry

class SystemVxoaBgpIPv6(SystemVxoaVRFTemp):
    """
    This is a template for BGP IPv6 testcases
    Steps:
    1. Config BGP on SP
    2. Add BGP peer on SP
    3. Config BGP on VR
    4. Verify BGP session is established
    5. Verify BGP routes on SP
    6. Verify BGP routes on VR
    7. Verify SD-Wan BGP routes on other SP

    author: npadala
    """

    def init(self):
        pass

    def setUp(self):
        self.vrf_init()
        self.ecva = self.sps[0]
        self.ecvb = self.sps[1]
        self.ecva_session = self.allspsessions[0]
        self.ecvb_session = self.allspsessions[1]
        self.segments = self.drive_data['all_segments']
        self.default_segment = self.segments[0]
        self.ecva_intfs = self.drive_data['ecva_interfaces']
        self.ecvb_intfs = self.drive_data['ecvb_interfaces']
        self.vr_intfs = self.drive_data['vr_intfs']
        self.ecva_default_seg_ipv6_static_rts = self.drive_data['ecva_def_seg_ipv6_static_rts']
        self.ecvb_default_seg_ipv6_static_rts = self.drive_data['ecvb_def_seg_ipv6_static_rts']
        self.ecvb_def_seg_ipv6_other_nw = self.drive_data['ecvb_def_seg_ipv6_other_nw']
        self.ecva_def_seg_ipv6_other_nw = self.drive_data['ecva_def_seg_ipv6_other_nw']
        self.tb_vrs = self.drive_data['vrs']
        self.vr_g1_ips = [self.tb_params[x + '-G1'] for x in self.tb_vrs]
        self.vr_g2_ips = [self.tb_params[x + '-G2'] for x in self.tb_vrs]
        self.vr3_ipv6_static_rts = self.drive_data['vr3_ipv6_static_routes']
        self.vr4_ipv6_static_rts = self.drive_data['vr4_ipv6_static_routes']
        self.vr5_ipv6_static_rts = self.drive_data['vr5_ipv6_static_routes']
        self.vr6_ipv6_static_rts = self.drive_data['vr6_ipv6_static_routes']
        self.vr7_ipv6_static_rts = self.drive_data['vr7_ipv6_static_routes']
        self.vr5_ipv6_other_nw = self.drive_data["vr5_ipv6_other_nw"]
        self.vr3_ipv6_other_nw = self.drive_data["vr3_ipv6_other_nw"]
        self.vr4_ipv6_other_nw = self.drive_data['vr4_ipv6_other_nw']
        self.ecva_lbk_ip = self.drive_data['ecva_lbk_ip'][0]
        self.vr3_lbk_ip = self.drive_data['vr3_lbk_ip'][0]
        self.attrs = self.drive_data["bgp_attributes"]
        self.vr_names = None
        self.vrs = None
        self.sp = self.ecvb
        self.segment = self.default_segment
        self.sp_asn = 100
        self.sp_rtr_id = (lab_credentials.get('ip_0013'))
        self.graceful_restart = False
        self.max_restart_time = 120
        self.stale_path_time = 150
        self.as_path_propagate = False
        self.log_bgp_update_msgs = False
        self.enable_gms_marked = False
        self.peer_ip = None
        self.peer_directly_connected = True     # single hop
        self.peer_local_interface = 'any'
        self.peer_asn = None
        self.peer_as_override = False
        self.peer_type = 'Branch'
        self.peer_enable = True
        self.peer_soft_reconfig = True
        self.peer_next_hop_self = False
        self.peer_rtmap_inbound = self.drive_data['bgp_in_rtmap'][0]
        self.peer_rtmap_outbound = self.drive_data['bgp_out_rtmap'][0]
        self.default_seg_subsh_rtmap = self.drive_data['subsh_rtmap'][0]
        self.peer_pe_rtmap_inbound = self.drive_data['bgp_pe_in_rtmap'][0]
        self.peer_pe_rtmap_outbound = self.drive_data['bgp_pe_out_rtmap'][0]
        self.peer_bfd_desired = False
        self.peer_keep_alive_timer = 30
        self.peer_hold_timer = 90
        self.peer_md5_pwd = ''
        self.peer_gms_marked = False
        self.exp_sp_bgp_peers = None
        self.exp_sp_bgp_rts = None
        self.exp_sp_sdwan_bgp_rts = None
        self.bgp_vr = None
        self.vr_bgp_neighbor = None
        self.vr_asn = 100
        self.vr_remote_as = 100
        self.vr_redistribute = ['connected', 'static']
        self.vr_md5_pwd = ''
        self.multi_hop = False
        self.max_hop_cnt = None
        self.exp_vr_bgp_rts = None
        self.sp = self.sdwan_src_sp = self.ecvb
        self.sdwan_dst_sp = self.ecva
        self.vr_bfd = False
        self.local_ip = None       # bfd config in vr
        self.loopback = False
        self.init()
        self.BGPCli = BGPCli(self.sps, [self.ecva_session, self.ecvb_session])
        if self.vrs:
            for vr in self.vrs:
                vr['vr_sess'].execute("terminal length 0")
        self.step.genInfo("Completed Initial setup")

    def before(self):
        pass
    
    def after(self):
        pass
    
    def addAdditionalBgpPeersOnSp(self):
        pass
    
    def addAdditionalBgpConfOnVr(self):
        pass
    
    def systemVxoaBgpIPv6(self):
        self.before()
        self.configBgpOnSp(self.sp, segment=self.default_segment, asn=self.sp_asn, rtr_id=self.sp_rtr_id,
                           graceful_restart=self.graceful_restart, max_restart_time=self.max_restart_time, 
                           stale_path_time=self.stale_path_time, as_path_propagate=self.as_path_propagate, 
                           log_bgp_update_msgs=self.log_bgp_update_msgs, enable_gms_marked=self.enable_gms_marked)
        self.addBgpPeerOnSP(self.sp, segment=self.default_segment, peer_ip=self.peer_ip,
                            directly_connected=self.peer_directly_connected, local_interface=self.peer_local_interface, 
                            peer_asn=self.peer_asn, as_override=self.peer_as_override, peer_type=self.peer_type, 
                            enable=self.peer_enable, soft_reconfig=self.peer_soft_reconfig, 
                            next_hop_self=self.peer_next_hop_self, rtmap_inbound=self.peer_rtmap_inbound,
                            rtmap_outbound=self.peer_rtmap_outbound, bfd_desired=self.peer_bfd_desired, 
                            keep_alive_timer=self.peer_keep_alive_timer, hold_timer=self.peer_hold_timer, 
                            md5_passwd=self.peer_md5_pwd, gms_marked=self.peer_gms_marked)
        self.addAdditionalBgpPeersOnSp()
        self.configIPv6BgpOnVR(self.bgp_vr, self.vr_bgp_neighbor, multi_hop=self.multi_hop, max_hop_cnt=self.max_hop_cnt,
                               vr_asn=self.vr_asn, remote_as=self.vr_remote_as,
                               redistribute=self.vr_redistribute, password=self.vr_md5_pwd,
                               loopback=self.loopback)
        self.addAdditionalBgpConfOnVr()
        if self.peer_bfd_desired:
            assert_true(self.isBgpPeersStateEstablished(self.sp, self.exp_sp_bgp_peers, self.default_segment,
                                                        time_out=360))
        else:
            assert_true(self.isBgpPeersStateEstablished(self.sp, self.exp_sp_bgp_peers, self.default_segment))
        time.sleep(60)
        self.verifySpBgpRoutes(self.sp, self.exp_sp_bgp_rts, self.default_segment)
        self.verifyVrBgpRoutes(self.bgp_vr, self.exp_vr_bgp_rts, full_details=False)
        self.verifySpSdwanBgpRoutes(self.sdwan_dst_sp, self.sdwan_src_sp, self.exp_sp_sdwan_bgp_rts, self.default_segment)

        self.after()

    def getSpSdwanRoutes(self, sp, received_from_sp, segment='Default', full_details=False):
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_SUBNETS3_ALL % segment_id, sp)
        ospf_data = [x['state'] for x in rest_data['subnets']['entries'] if x['state']['learned'] and x['state']['peername'] == received_from_sp]
        routes = []
        if full_details:
            details_list = ['subnet', 'next_hop', 'interface', 'state', 'metric', 'admin_distance', 'tag']
            for data in ospf_data:
                route_details = [data['prefix'], data['nextHop'], data['ifName'], data['state'], data['metric'], data['adminDistance'], data['routeTag']]
                routes.append(dict(list(zip(details_list, route_details))))
        else:
            for data in ospf_data:
                routes.append(data['prefix'])
        return routes

    def getVrBgpRoutes(self, vr, connected=False, full_details=False):
        self.step.genStep("Getting IPv6 BGP routes on VR: %s" % vr['name'])
        vr_sess = vr['vr_sess']
        o = vr_sess.execute('sh ipv6 route bgp').split('\n')
        bgp_routes = [v for v in o if re.search('B\s+\d+\:\:\d+', v)]
        if connected:
            cnctd_routes = [v for v in o if re.search('B\s+(\d+\:\:\/\d+)', v)]
            bgp_routes = bgp_routes + cnctd_routes
        routes = []
        if full_details:
            details_list = ['prefix', 'admin_distance', 'metric']
            for route in bgp_routes:
                details = route.split()
                prefix = details[1].split('/')[0]
                admin_distance, metric = details[2][1:-1].split('/')
                # next_hop = re.search(r'\s+via\s(\d+\:\:\d+)', o[o.index(route)+1])[1]
                route_details = [prefix, admin_distance, metric]
                routes.append(dict(list(zip(details_list, route_details))))
        else:
            for route in bgp_routes:
                routes.append(route.split()[1])
        return routes

    def getSpBgpRoutes(self, sp, segment='Default', full_details=False):
        self.step.genStep('Getting BGP routes on the appliance %s %s segment' % (sp['name'], segment))
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_SUBNETS3_ALL % segment_id, sp)
        ospf_data = [x['state'] for x in rest_data['subnets']['entries'] if x['state']['learned_bgp']]
        routes = []
        if full_details:
            details_list = ['subnet', 'next_hop', 'interface', 'state', 'metric', 'admin_distance', 'tag', 'community']
            for data in ospf_data:
                route_details = [data['prefix'], data['nextHop'], data['ifName'], data['state'], data['metric'], data['adminDistance'], data['routeTag'], data['community']]
                routes.append(dict(zip(details_list, route_details)))
        else:
            for data in ospf_data:
                routes.append(data['prefix'])
        return routes

    @retry((AssertionError, AttributeError), delay=5, tries=5)
    def verifySpBgpRoutes(self, sp, exp_routes, segment='Default', full_details=False, negative=False):
        self.step.genStep('Verifying BGP routes on the appliance %s.' % sp['name'])
        act_routes = self.getSpBgpRoutes(sp, segment, full_details=full_details)
        self.step.genInfo('Expected BGP routes on the appliance "%s" are: %s, actual BGP rotes are: %s' % (sp['name'], exp_routes, act_routes))
        # assert_true(all(map(lambda x: True if x in act_routes else False, exp_routes)), 'Expected BGP routes are missing on the appliance %s.' % sp['name'])
        assert_false(all(map(lambda x: True if x in act_routes else False, exp_routes)),
                     'Expected BGP routes are found on the appliance %s.' % sp['name']) if negative else \
            assert_true(all(map(lambda x: True if x in act_routes else False, exp_routes)),
                        'Expected BGP routes are missing on the appliance %s.' % sp['name'])

    @retry((AssertionError, AttributeError), delay=5, tries=4)
    def verifyVrBgpRoutes(self, vr, exp_routes, full_details=False, connected=False, negative=False):
        self.step.genStep('Verifying BGP routes on the VR %s.' % vr['name'])
        act_routes = self.getVrBgpRoutes(vr, connected, full_details)
        self.step.genInfo('Expected BGP routes on the VR "%s" are: %s, actual BGP rotes are: %s' % (vr['name'], exp_routes, act_routes))
        assert_false(all(map(lambda x: True if x in act_routes else False, exp_routes)),
                    'Expected BGP routes are found on the VR %s.' % vr['name']) if negative else \
            assert_true(all(map(lambda x: True if x in act_routes else False, exp_routes)),
                    'Expected BGP routes are missing on the VR %s.' % vr['name'])

    @retry((AssertionError, AttributeError), delay=5, tries=4)
    def verifySpSdwanBgpRoutes(self, dst_sp, src_sp, exp_routes, segment='Default', full_details=False):
        self.step.genStep('Verifying SDWan BGP routes on the appliance %s.' % dst_sp['name'])
        act_routes = self.getSpSdwanRoutes(dst_sp, src_sp['name'], segment, full_details)
        self.step.genInfo('Expected BGP SD-wan routes on the appliance "%s" are: %s, all the actual SD-WAN routes (BGP and other SD-wan routes) are: %s' % (dst_sp['name'], exp_routes, act_routes))
        assert_true(all(map(lambda x: True if x in act_routes else False, exp_routes)), 'Expected BGP Sdwan routes are missing on the appliance %s.' % dst_sp['name'])

    def rebootAppliance(self, sp_sess, wait_time=30):
        self.step.genStep("Reboot the appliance %s." % sp_sess.hostname)
        sp_sess.execute("write memory")
        sp_sess.execute("reboot")

        session.waitForAppliancesToReboot([sp_sess])
        sp_sess.close()
        self.step.genInfo("Sleep %s seconds." % wait_time)
        time.sleep(wait_time)

    def configBgpOnSp(self, sp, segment='Default', asn=100, rtr_id=(lab_credentials.get('ip_0013')), graceful_restart=False, max_restart_time=120,
                  stale_path_time=150, as_path_propagate=False, log_bgp_update_msgs=False, enable_gms_marked=False):
        self.step.genStep('Configuring BGP on the %s segment on the appliance %s.' % (segment, sp['name']))
        rest_data = {
                    "asn": asn,
                    "enable": True,
                    "enable_gms_marked": enable_gms_marked,
                    "graceful_restart_en": graceful_restart,
                    "log_nbr_msgs": log_bgp_update_msgs,
                    "remote_as_path_advertise": as_path_propagate,
                    "rtr_id": rtr_id
                    }
        if graceful_restart:
            rest_data['max_restart_time'] = max_restart_time
            rest_data['stale_path_time'] = stale_path_time

        segment_id = self.get_segment_id(segment)
        appliancePostBySp(RestURL.VRF_BGP_CONFIG % segment_id, rest_data, sp)

    def addBgpPeerOnSP(self, sp, segment='Default', peer_ip=None, directly_connected=True, local_interface='any', peer_asn=None, as_override=False, peer_type='Branch', enable=True, soft_reconfig=True, next_hop_self=False, rtmap_inbound='default_rtmap_bgp_inbound_br',
                       rtmap_outbound='default_rtmap_bgp_outbound_br', bfd_desired=False, keep_alive_timer=30, hold_timer=90, md5_passwd='', gms_marked=False):
        self.step.genStep('Adding BGP peer %s on the %s segment on the appliance %s.' % (peer_ip, segment, sp['name']))
        segment_id = self.get_segment_id(segment)
        rest_data = applianceGetBySp(RestURL.VRF_BGP_CONFIG_NEIGHBOR % segment_id, sp)
        new_peer_data = {
                            "self": peer_ip,
                            "enable": enable,
                            "directly_connected": directly_connected,
                            "gms_marked": gms_marked,
                            "hold": hold_timer,
                            "ka": keep_alive_timer,
                            "lcl_interface": local_interface,
                            "store_received_routes": soft_reconfig,
                            "next_hop_self": next_hop_self,
                            "password": md5_passwd,
                            "remote_as": peer_asn,
                            "as_override": as_override,
                            "rtmap_inbound": rtmap_inbound,
                            "rtmap_outbound": rtmap_outbound,
                            "bfd_desired": bfd_desired,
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

    def isBgpPeersStateEstablished(self, sp, peers=[], segment='Default', time_out=180):
        self.step.genStep('Check the BGP peer "%s" state is established or not on the %s segment on the appliance %s.' % (peers, segment, sp['name']))
        peer_cnt = len(peers)
        established_state = False
        exp_result = ['Established']*peer_cnt
        t = 0
        loop_cnt = 1
        while t <= time_out:
            self.step.genInfo("Loop count: %s" % loop_cnt)
            act_result = self.getBgpPeersState(sp, segment, peers)
            if exp_result == act_result:
                established_state = True
                break
            else:
                time.sleep(10)
                t += 10
                loop_cnt +=1
        return established_state

    def isBgpPeersStateAdminDown(self, sp, peers=[], segment='Default', time_out=180):
        self.step.genStep('Check the BGP peer "%s" state is Admin down or not on the %s segment on the appliance %s.' % (peers, segment, sp['name']))
        peer_cnt = len(peers)
        is_admin_down = False
        exp_result = ['Admined Down']*peer_cnt
        t = 0
        loop_cnt = 1
        while t <= time_out:
            self.step.genInfo("Loop count: %s" % loop_cnt)
            act_result = self.getBgpPeersState(sp, segment, peers)
            if exp_result == act_result:
                is_admin_down = True
                break
            else:
                time.sleep(10)
                t += 10
                loop_cnt +=1
        return is_admin_down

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

    def configIPv6BgpOnVR(self, vr, neighbor=None, multi_hop=False, max_hop_cnt=255, vr_asn=100, remote_as=100, redistribute=['connected', 'static'], password='', remove=False, loopback=False):
        self.step.genStep("Configure bgp on the VR: %s" % vr['name'])
        vr_session = vr['vr_sess']
        vr_bgp_as = getVRBGPAS(vr_session)
        vr_session.execute("")
        vr_session.execute("conf t")
        if vr_bgp_as != vr_asn:
            vr_session.execute("no router bgp %s" % vr_bgp_as)
        else:
            vr_session.execute("no router bgp %s" % vr_asn)
        if remove:
            return
        vr_session.execute("router bgp %s" % vr_asn)
        vr_session.execute("neighbor %s remote-as %s" % (neighbor, remote_as))
        if multi_hop:
            vr_session.execute("neighbor %s ebgp-multihop %s" % (neighbor, max_hop_cnt))
        if password != '':
            vr_session.execute("neighbor %s password %s" % (neighbor, password))
        if loopback:
            vr_session.execute("neighbor %s update-source Loopback1" % (neighbor))
        # if vr_bfd:
        #     if ((multi_hop) and (vr_asn == remote_as)):
        #         vr_session.execute("neighbor {} fall-over bfd multi-hop".format(neighbor))
        #     else:
        #         vr_session.execute("neighbor {} fall-over bfd".format(neighbor))
        vr_session.execute("bgp log-neighbor-changes")
        vr_session.execute("no bgp default ipv4-unicast")
        vr_session.execute("address-family ipv6 unicast")
        for item in redistribute:
            vr_session.execute("redistribute %s" % item)
        vr_session.execute("neighbor %s activate" % neighbor)
        vr_session.execute("ip bgp-community new-format")
        vr_session.execute("end")
        vr_session.execute("write mem")
        time.sleep(5)

    def confIPv6Intfcs(self, vr, intfc, ip, vlan_id=None, remove=False):
        if vr:
            vr_sess = vr['vr_sess']
            if remove:
                vr_sess.execute('conf t')
                if vlan_id:
                    vr_sess.execute('interface %s' % intfc + '.' + str(vlan_id))
                else:
                    vr_sess.execute('interface %s' % intfc)
                vr_sess.execute('no ipv6 address %s' % ip)
                vr_sess.execute('end')
                vr_sess.execute('write memory')
                return
            if intfc and ip:
                vr_sess.execute('conf t')
                vr_sess.execute('ipv6 unicast-routing')
                if vlan_id:
                    vr_sess.execute('interface %s' % intfc + '.' + str(vlan_id))
                    vr_sess.execute('encapsulation dot1Q %s' % str(vlan_id))
                else:
                    vr_sess.execute('interface %s' % intfc)
                vr_sess.execute('ipv6 address %s' % ip)
                vr_sess.execute('no shut')
                vr_sess.execute('end')
                vr_sess.execute('write memory')
            else:
                self.step.genInfo('No intfc/IP provided to configure')
        else:
            self.step.genInfo('VR is not provided to config IPv6 interface.')

    def confIPv6StaticRtsInVr(self, vr=None, rts=[], remove=False):
        """
        Configs the given IPv6 static routes
        :param:
            vr_sess: VR session
            rts: list of dictionaries with routes info to add
                 e.g. [{'route': <redacted-ip>/128, 'nh': 'Null0'} , {'route': <redacted-ip>/128, 'nh': '<redacted-ip>'}]
            remove: True or False
`       :return
        """
        if vr:
            vr_sess = vr['vr_sess']
            if rts:
                vr_sess.execute('conf t')
                for rt in rts:
                    vr_sess.execute('no ipv6 route %s' % rt['route'])
                    if not remove:
                        self.step.genInfo('Adding static route %s in vr: %s' % (rt['route'], vr['name']))
                        vr_sess.execute('ipv6 route %s %s' % (rt['route'], rt['nh']))
                vr_sess.execute('end')
                vr_sess.execute('write memory')
            else:
                self.step.genInfo('No routes provided to add')
        else:
            self.step.genInfo('VR is not provided to add the static routes.')

    def addIPv6StaticRoutesOnSp(self, sp, segment="Default", prefixes=[], nexthop=("::"), interface="default", metric=50, dir="ANY", comment=''):
        self.step.genStep("Adding routes %s on the %s segment on the appliance %s." % (prefixes, segment, sp['name']))
        segment_id = self.get_segment_id(segment)
        rest_data = applianceGetBySp(RestURL.VRF_SUBNETS3_CONFIGURED % segment_id, sp)
        if not rest_data:
            rest_data['prefix'] = {}
        for prefix in prefixes:
            data = {
                    "self": prefix,
                    "nhop": {
                        nexthop: {
                            "interface": {
                                interface: {
                                    "comment": comment,
                                    "metric": metric,
                                    "dir": dir,
                                    "gms_marked": False
                                }
                            }
                        }
                    }
                }
            rest_data['prefix'][prefix] = data
        appliancePostBySp(RestURL.VRF_SUBNETS3_CONFIGURED % segment_id, rest_data, sp)

    def removeStaticRoutesOnSp(self, sp, segment="Default", prefixes=[]):
        segment_id = self.get_segment_id(segment)
        rest_data = applianceGetBySp(RestURL.VRF_SUBNETS3_CONFIGURED % segment_id, sp)
        if rest_data:
            self.step.genStep("Removing the routes %s on the %s segment on the appliance %s." % (prefixes, segment, sp['name']))
            for prefix in prefixes:
                rest_data['prefix'].pop(prefix, None)
            appliancePostBySp(RestURL.VRF_SUBNETS3_CONFIGURED % segment_id, rest_data, sp)
        else:
            self.step.genInfo('No routes present')

    def deleteRouteMap(self, sp, map_names=[], map_type='subshare-out'):
        '''
        map_type: subshare-out,
                  ospf-out,
                  bgp-inbound,
                  bgp-outbound
        '''
        if map_type.lower() == 'subshare-out':
            url = RestURL.ROUTE_REDIST_MAP_SS_OUT
        elif map_type.lower() == 'ospf-out':
            url = RestURL.ROUTE_REDIST_MAP_OSPF_OUT
        elif map_type.lower() == 'bgp-inbound':
            url = RestURL.ROUTE_REDIST_MAP_BGP_IN
        elif map_type.lower() == 'bgp-outbound':
            url = RestURL.ROUTE_REDIST_MAP_BGP_OUT
        else:
            self.step.genInfo('Please provide a valid route map type.')
            return
        maps = applianceGetBySp(url, sp)
        for map_name in map_names:
            maps.pop(map_name, None)
        self.step.genStep('Removing the %s routes maps %s.' % (map_name, map_names))
        appliancePostBySp(url, maps, sp)

    def createLoopbackAndAddIPsInVR(self, vr=None, loopbacks=[], lo_ips=[[]]):
        """
        e.g: loopbacks: ['1', '2', '3'],
             lo_ips: ['<redacted-ip>/128'], ['<redacted-ip>/128'], ['<redacted-ip>/128']]
        """
        self.step.genStep('Creating loopbacks %s on the vr: %s.' %(loopbacks, vr['name']))
        vr_sess = vr['vr_sess']
        vr_sess.execute('conf t')
        for cnt, loopback in enumerate(loopbacks):
            vr_sess.execute('no interface loopback %s' % loopback)
            vr_sess.execute('interface loopback %s' % loopback)
            if lo_ips[cnt]:
                self.step.genStep('Addding ips %s on the loopback %s on the vr: %s.' % (lo_ips[cnt], loopbacks[cnt], vr['name']))
                for ip in lo_ips[cnt]:
                    vr_sess.execute('ip address %s %s' % (ip))
                vr_sess.execute('exit')
        vr_sess.execute('end')

    def deleteLoopbacksInVR(self, vr, loopbacks=[]):
        """
        e.g: loopbacks: ['0', '1', '2']
        """
        vr_sess = vr['vr_sess']
        self.step.genStep('Deleting loopbacks %s on the vr: %s.' % (loopbacks, vr['name']))
        vr_sess.execute('conf t')
        for loopback in loopbacks:
            vr_sess.execute('no interface loopback %s' % loopback)
        vr_sess.execute('end')

    def execute_rtm_redist(self, sp_sess, type="br"):
        """
        :param sp_sess:
        :param type: Appliance session
        :return: dictionary(Parse CLI output and return a dictionary with rules priority as keys)
        :sample output:
        #autovrf6-ecva (config) # show rtm redist br
        #RTM Redistribution Information
        #
        #VRF default, VRF ID 0
        #List ID Prio  Src Prot  Dest Prot Path Typ filter  OSPFflt NWOrigin   SetListId ACLId NW Path Type     MetricConv Metric OSPFtag                             AddrFilt         AddrTyp  Redist?
        #------- ----- --------- --------- ---------------- ------- ---------- --------- ----- ---------------- ---------- ------ -------                             ---------------- -------- -------
        #1       10    Unknown   All       N/A              N/A     N/A        0         0     None             Same       1      0                                   0.0.0.0          IPV4     NO
        #2       100   Local     BGP       N/A              N/A     IGP        0         0     None             Same       1      0                                   0.0.0.0          IPV4     YES
        #3       102   OSPF      BGP       N/A              N/A     IGP        3         0     None             Same       1      0                                   0.0.0.0          IPV4     YES
        #6       65520 Local     OSPF      Static           N/A     N/A        0         0     OSPF Type2 Extnl Same       50     0                                   0.0.0.0          IPV4     NO
        #7       65535 BGP       OSPF      N/A              N/A     N/A        0         0     OSPF Type2 Extnl Same       50     0                                   0.0.0.0          IPV4     NO
        """
        ret_dic = {}
        cmd = "show rtm redist " + type
        output = sp_sess.execute(cmd)
        self.step.genInfo(output)
        lines = output.split('\n')
        for line in lines:
            if line[0].isdigit():
                prio = line[8:13].strip()
                ret_dic[prio] = dict()
                ret_dic[prio]['src_proto'] = line[14:23].strip()
                ret_dic[prio]['dst_proto'] = line[24:33].strip()
                ret_dic[prio]['redist'] = line[-8:].strip()
        return ret_dic

    def match_rtm_redist_output(self, sp_sess, rtmap):
        """
        :param sp_sess:Appliance session
        :param rtmap: Applicable Route Map for validation
        :return:
        """
        # rtmap = {"default_rtmap_to_ospf":{
        #     "map_type": "ospf-out", "prio": {
        #         "65515": {"set": {"action": "permit"},
        #                   "match": {"src_proto": "subshare"}, "comment": "", "gms_marked": False, "enabled": True},
        #         "65520": {"set": {"action": "deny"},
        #                   "match": {"src_proto": "local"}, "comment": "","gms_marked": False,"enabled": True},
        #         "65535": {"set": {"action": "deny"},
        #                   "match": {"src_proto": "bgp"}, "comment": "", "gms_marked": False,"enabled": True}}}}
        # ret_dic = {'102': {'redist': 'YES', 'src_proto': 'OSPF', 'dst_proto': 'BGP'},
        #            '10': {'redist': 'NO', 'src_proto': 'Unknown', 'dst_proto': 'All'},
        #            '100': {'redist': 'YES', 'src_proto': 'Local', 'dst_proto': 'BGP'},
        #            '65520': {'redist': 'NO', 'src_proto': 'Local', 'dst_proto': 'OSPF'},
        #            '65535': {'redist': 'NO', 'src_proto': 'BGP', 'dst_proto': 'OSPF'}}
        # time.sleep(10)
        ret_dic = self.execute_rtm_redist(sp_sess)
        for key in rtmap:
            for prio in rtmap[key]["prio"]:
                if rtmap[key]["prio"][prio]["set"]["action"] == "permit":
                    assert_true(ret_dic[prio]["redist"] == "YES", "rtmap action for rule with priority %s "
                                                                  "doesn't matches with "
                                                                  "rtm redist cli output config" % prio)
                elif rtmap[key]["prio"][prio]["set"]["action"] == "deny":
                    assert_true(ret_dic[prio]["redist"] == "NO", "rtmap action for rule with priority %s "
                                                                 "doesn't matches with "
                                                                 "rtm redist cli output config" % prio)
    def configIPv6IPSECtunnelOnVR(self, vr, self_ip, peer_ip, vti_ip=(lab_credentials.get('ip6_0796')), key="ecorg",tunnel_name='tunnel100', remove=False):
        """
        Remove Existing Tunnel
        Define IPSEC Configuration
        Configure Tunnel Interface
        Apply static route
        :param vr: VR session
        :param self_ip: Self IP of the VR
        :param peer_ip: Peer IP which is SP IP.
        :param vti_ip: VTI IP of the VR
        :param key: Pre-shared key for IPSEC
        :param tunnel_name: Name of the tunnel interface
        :param remove: True or False, if True, it will remove the existing tunnel configuration
        Author: Daneswari
        """
        self.step.genStep("Configure ipsec tunnel on the VR: %s" % vr['name'])
        vr_session = vr['vr_sess']
        vr_session.execute("")
        vr_session.execute("conf t")
        vr_session.execute("no interface %s" % tunnel_name)
        if remove:
            return
        vr_ipsec_tunnel_config = f"""
crypto ikev2 proposal PROP-SITE2-new-ipv6 
 encryption aes-cbc-256
 integrity sha256
 group 14
crypto ikev2 policy POL-SITE2-new-ipv6 
 proposal PROP-SITE2-new-ipv6
crypto ikev2 keyring KR-2
 peer autovrf6-ecvb
  address {peer_ip}/64
  pre-shared-key {key}
 !
crypto ikev2 profile SITE2-PROFILE-new-ipv6
 match identity remote address {peer_ip}/64
 authentication local pre-share
 authentication remote pre-share
 keyring local KR-2
crypto isakmp policy 1
 encr aes
 authentication pre-share
 group 2  
 lifetime 21600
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
 set peer {peer_ip}
 ! Group  is not an IPv6 group
 set security-association lifetime seconds 21600
 set security-association replay window-size 1024 
 set transform-set SITE2-TS-new-ipv6 
 set pfs group14
 set ikev2-profile SITE2-PROFILE-new-ipv6
!
interface {tunnel_name}
 no ip address
 ipv6 address {vti_ip}/64
 ipv6 enable
 tunnel source {self_ip}
 tunnel mode ipsec ipv6
 tunnel destination {peer_ip}
 tunnel protection ipsec profile ipv6_ipsec_pro
 !
 ipv6 route <redacted-ip>/64 <redacted-ip>
"""
        logging.info("Config being applied on VR2: \n%s" % vr_ipsec_tunnel_config)
        vr_cmds = []
        for line in vr_ipsec_tunnel_config.splitlines():
            vr_cmds.append(line)
        vr_cmds.append("end")
        self.config_vr(vr_session, cmd_list=vr_cmds)

    def configIPv6IPSECtunnelOnSP(self, sp,self_ip,peer_ip,key="ecorg",tunnel_name='ipv6_tunnel_IPSEC'):
        """
        Creates IPSEC tunnel on the SP using rest API.
        :param sp: SP appliance
        :param self_ip: Self IP of the SP
        :param peer_ip: Peer IP VR ip.
        :param key: Pre-shared key for IPSEC
        :param tunnel_name: Name of the tunnel
        Author: Daneswari
        """
        self.step.genStep('Create IPSEC tunnel'.format(tunnel_name))
        data = {
  tunnel_name: {
    "alias": tunnel_name,
    "ipsec_suite_b": "none",
    "mode": "ipsec_ip",
    "source": self_ip,
    "local_vrf": 0,
    "destination": peer_ip,
    "peername": "",
    "admin": "up",
    "max_bw_auto": True,
    "max_bw": 0,
    "nat_mode": "none",
    "ipsec_enable": True,
    "ipsec": {
      "security": {
        "ah": {
          "algorithm": "sha256"
        },
        "esp": {
          "algorithm": "aes256"
        }
      },
      "ipsec_suite_b": "none",
      "lifetime": 21600,
      "lifebytes": 0,
      "pfs": True,
      "pfsgroup": "14",
      "ike_aalg": "sha256",
      "ike_ealg": "aes256",
      "ike_prf": "prfsha256",
      "dhgroup": "14",
      "ike_lifetime": 21600,
      "dpd_delay": 10,
      "dpd_retry": 3,
      "id_type": "address",
      "id_str": "",
      "exchange_mode": "aggressive",
      "ike_version": "2",
      "ike_id_local": "",
      "ike_id_remote": ""
    },
    "ipsec_arc_window": "1024",
    "peerAuthModes": [
      0
    ],
    "presharedkey": f"{key}"
  }
}
        self.nepk = self.gmsrest.getAppliancesNepk(sp['name'])
        postGmsRestSession(GmsRestURL.APPLIANCE_PT_TUNNEL%(self.nepk), data)

    def deleteIPv6IPSECtunnelOnSP(self,sp, tunnel_name="ipv6_tunnel_IPSEC"):
        """"
        Deletes IPSEC tunnel on the SP using rest API.
        :param sp: SP appliance
        :param tunnel_name: Name of the tunnel
        Author: Daneswari
        """
        self.step.genStep("Delete ipsec tunnel {} on appliance".format(tunnel_name))
        self.nepk = self.gmsrest.getAppliancesNepk(sp['name'])
        postGmsRestSession(GmsRestURL.APPLIANCE_PT_TUNNEL_delete % (self.nepk), [tunnel_name])
    def verifyIpv6IpsecTunnelUp(self, spsession, tunnel="ipv6_tunnel_IPSEC"):
        """
        Verifies if the IPSEC tunnel is up on the SP appliance.
        :param spsession: SP appliance session
        :param tunnel: Name of the tunnel
        Author: Daneswari
        """
        output = ""
        for i in range(30):
            output = spsession.execute("show tunnel %s" % tunnel)
            if "Up - Active" in output:
                break
            else:
                time.sleep(10)
        assert_true("Up - Active" in output, "Ipsec tunnel is not up")

    def configIPv6VTIOnSP(self, sp, sp_vti_name, sp_vti_ip,tunnel_name='ipv6_tunnel_IPSEC', mask="64", side="lan",label=5,
                      zone_id=0):
        """
        Configures VTI interface on the SP appliance using rest API.
        :param sp: SP appliance
        :param sp_vti_name: Name of the VTI interface
        :param sp_vti_ip: IP address of the VTI interface
        :param tunnel_name: Name of the tunnel
        :param mask: Subnet mask for the VTI interface
        :param side: Side of the VTI interface (lan or wan)
        :param label: Label for the VTI interface
        :param zone_id: Zone ID for the VTI interface
        Author: Daneswari
        """
        self.step.genStep('Create vti interface {} on appliance'.format(sp_vti_name))
        vtidata = {
            sp_vti_name: {
                "ipaddr": sp_vti_ip,
                "nmask": mask,
                "tunnel": tunnel_name,
                "side": side,
                "label": label,
                "zone": zone_id,
                "gms_marked": "false"
            }
        }
        appliancePostBySp(RestURL.VTI, vtidata, sp)
    def verifyipv6VTIOnSP(self,spsession,iface="vti1", ipv6=(lab_credentials.get('ip6_0795'))):
        """
        Verifies if the VTI interface is up on the SP appliance.
        :param spsession: SP appliance session
        :param iface: Name of the VTI interface
        :param ipv6: IPv6 address of the VTI interface
        Author: Daneswari
        """
        for i in range(20):
            output = spsession.execute("show interfaces %s" % iface)
            req_responce =[
                "Admin up:           yes",
                "Link up:            yes",
                f"IPv6 address:       {ipv6}"
            ]
            res = [i in output for i in req_responce]
            if all(res):
                break
            else:
                time.sleep(10)

        assert_true(all(res), "VTI interfac is down")

    def add_internal_subnet(self, type, ip):
        """
        Adds a new internal subnet to the GMS REST API.
        :param type: Type of the internal subnet (e.g., 'ipv4', 'ipv6')
        :param ip: IP address of the internal subnet
        Author: Daneswari
        """
        self.step.genStep(f"Adding new internal subnet {type} {ip}")
        subnet_data = getGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2)
        if ip not in subnet_data[type]:
            subnet_data[type].append(ip)
            postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2, subnet_data)
            time.sleep(60) # Waiting for sync
            self.step.genInfo("New internal subnets added")
        else:
            self.step.genInfo(f"Internal subnet {ip} already exists in {type} subnets")

    def deleteIPv6VTIOnSP(self,sp, vti_name):
        """
        Deletes VTI interface on the SP appliance using rest API.
        :param sp: SP appliance
        :param vti_name: Name of the VTI interface to be deleted
        Author: Daneswari
        """
        self.step.genStep("Delete vti interface {} on appliance".format(vti_name))
        vti_data = applianceGetBySp(RestURL.VTI, sp)
        if vti_data:
            tail_url = RestURL.VTI + "/" + vti_name
            applianceRestDeleteBySp(tail_url, sp)

    def ping_SP_vti_iface(self, vr, vti_ip):
        """
        Pings the VTI interface from the VR to verify connectivity.
        :param vr: VR session
        :param vti_ip: IP address of the VTI interface
        :return: True if ping is successful, False otherwise
        Author: Daneswari
        """
        self.step.genStep(f"ping from VR to SP vti interface {vti_ip}")
        vr_session = vr['vr_sess']
        vr_session.execute("")
        self.step.genInfo("*****************************************************")
        self.step.genInfo("Confiuration of VR5 for reference")
        vr_session.execute("show running-config | s crypto")
        vr_session.execute("show running-config interface tunnel100")
        vr_session.execute("show running-config interface gigabitEthernet 1")
        self.step.genInfo("*****************************************************")
        #vr_session.execute("conf t")
        ping_result = vr_session.execute("ping %s" % vti_ip)
        return "Success rate is 100 percent" in ping_result

    def tearDown(self):
        try:
            self.disableBgp(self.sp, self.default_segment)
            list(map(lambda x: x.close(), self.allspsessions))
            self.configIPv6BgpOnVR(vr=self.bgp_vr, remove=True)
            self.step.genStep("Close VR sessions.")
            clearAllVRInfo(self.vrs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def enable_bfd_globally(self, sp, enable=True, segment="Default", min_tx=300, min_rx=300, multiplier=3):
        segment_id = self.get_segment_id(segment=segment)
        rest_url = RestURL.BFD_CONFIG % segment_id
        rest_data = {
            "enable": enable,
            "minTxInterval": min_tx,
            "minRxInterval": min_rx,
            "detectMultiplier": multiplier
        }
        appliancePostBySp(rest_url, rest_data, sp)

    def ConfigVR(self,cmd,VR=None):
        if VR==None:
            VR=self.vrs[0]
        self.step.genStep('CLI cmd to be configured:{}'.format(cmd))
        VR['vr_sess'].execute('config terminal')
        for c in cmd:
            o=VR['vr_sess'].execute(c)
            logging.info('{}'.format(o))

    def config_bgp_route_map_sp(self, sp_id, **kwargs):
        rtmap_name = kwargs.get("rtmap_name", "default_rtmap_bgp_inbound_br")
        type = kwargs.get("type", "inbound")
        priority = kwargs.get("priority", "10")
        set_lp = kwargs.get("local_pref", "100")
        action = kwargs.get("action", "permit")
        bgp_med = kwargs.get("bgp_med", None)
        prefix = kwargs.get("prefix", None)
        bgp_community = kwargs.get("bgp_community", None)
        comm_flt = kwargs.get("comm_flt", None)
        comm_action = kwargs.get("comm_action", "append")
        src_proto = kwargs.get("src_proto", "bgp")
        delete = kwargs.get("delete", False)
        rtmap_to_delete = kwargs.get("rtmap_to_delete", None)
        nhop = kwargs.get('next_hop', None)
        as_prepend = kwargs.get('as_prepend', None)
        if not delete:
            rt_map_data = {rtmap_name: {
                "prio": {
                    priority: {
                        "set": {
                            "bgp_lcl_pref": set_lp,
                            "action": action
                        },
                        "match": {
                            "src_proto": src_proto
                        },
                        "comment": "",
                        "gms_marked": 'false',
                        "enabled": 'true'
                    }
                }}}

            rt_map_data[rtmap_name].update({"map_type": "bgp-outbound"}) if type == "outbound" else \
                rt_map_data[rtmap_name].update({"map_type": "bgp-inbound"})
            if prefix is not None: rt_map_data[rtmap_name]['prio'][priority]["match"].update({"prefix": prefix})
            if comm_flt is not None: rt_map_data[rtmap_name]['prio'][priority]["match"].update({"comm_flt": comm_flt})
            if bgp_med is not None: rt_map_data[rtmap_name]['prio'][priority]["set"].update({"bgp_med": bgp_med})
            if bgp_community is not None: rt_map_data[rtmap_name]['prio'][priority]["set"].\
                update({"bgp_community": bgp_community}); rt_map_data[rtmap_name]['prio'][priority]["set"].\
                update({"bgp_comm_action": comm_action})
            if nhop is not None: rt_map_data[rtmap_name]['prio'][priority]["set"].update({"nhop_addr": nhop})
            if as_prepend is not None: rt_map_data[rtmap_name]['prio'][priority]["set"].\
                update({"bgp_asn_prepend_cnt": as_prepend})
            self.step.genInfo("Route-map paylod: \n {}".format(rt_map_data))
            self.BGPCli.configBGPOutboundRouteMap(sp_id, rt_map_data) if type == "outbound" else \
                self.BGPCli.configBGPInboundRouteMap(sp_id, rt_map_data)
        else:
            if type == "inbound":
                self.step.genStep("Deleting the inbound route-maps")
                rtmaps_inbound = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, self.sps[sp_id])
                # rtmaps_outbound = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, sp_id)
                rtmaps_in = list(rtmaps_inbound.keys())
                # rtmaps_out = list(rtmaps_outbound.keys())
                if rtmap_to_delete is None:
                    exp_list = [self.peer_rtmap_inbound, self.peer_rtmap_outbound]
                else:
                    exp_list = [x for x in rtmaps_in if x not in rtmap_to_delete]
                for rtmap in rtmaps_in:
                    if rtmap not in exp_list:
                        rtmaps_inbound.pop(rtmap)
                self.step.genInfo("Inbound rtmap deletion payload: \n {}".format(rtmaps_inbound))
                appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, rtmaps_inbound, self.sps[sp_id])
            elif type == "outbound":
                self.step.genStep("Deleting the outbound route-maps")
                # rtmaps_inbound = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, self.sps[sp_id])
                rtmaps_outbound = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, self.sps[sp_id])
                # rtmaps_in = list(rtmaps_inbound.keys())
                rtmaps_out = list(rtmaps_outbound.keys())
                if rtmap_to_delete is None:
                    exp_list = [self.peer_rtmap_inbound, self.peer_rtmap_outbound]
                else:
                    exp_list = [x for x in rtmaps_out if x not in rtmap_to_delete]
                for rtmap in rtmaps_out:
                    if rtmap not in exp_list:
                        rtmaps_outbound.pop(rtmap)
                self.step.genInfo("Outbound rtmap deletion payload: \n {}".format(rtmaps_outbound))
                appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, rtmaps_outbound, self.sps[sp_id])

    def expected_bgp_attributes(self, prefixes, **kwargs):
        """
        To generate the expected prefixes with BGP attributes for verificationon the appliances.
        """
        exp_data = []
        peer_ip = kwargs.get("peer_ip")
        local_interface = kwargs.get("local_inf")
        state = kwargs.get("state", "UP")
        metric = kwargs.get("metric", 70)
        ad = kwargs.get("admin_distance", 20)
        tag = kwargs.get("tag", "0")
        community = kwargs.get("community", "")
        # next_hop = kwargs.get("nextHop", "")
        vr = kwargs.get("vr", False)
        if not vr:
            for route in prefixes:
                values = [route, peer_ip, local_interface, state, metric, ad, tag, community]
                exp_data.append(dict(zip(self.attrs, values)))
        else:
            attrs = ['prefix', 'admin_distance', 'metric']
            for route in prefixes:
                values = [route, str(ad), str(metric)]
                exp_data.append(dict(zip(attrs, values)))
        return exp_data

    @retry((Exception, AttributeError), delay=5, tries=4)
    def VerifyVrBgpCommunity(self, vr, prefixes, exp_community):
        """
        To verify the community tag for the IPv6 bgp reoutes in VR.
        """
        pattern1 = (r'BGP routing table entry for ((\d+::)(\d+\/\d+|\/\d+))')
        pattern2 = r'Community\:\s((\d+\:\d+\s?){1,10})'
        actual_data = {}
        for prefix in prefixes:
            response = vr['vr_sess'].execute("show bgp ipv6 unicast {}".format(prefix))
            route = re.search(pattern1, response)
            community = re.search(pattern2, response)
            act_community = community.group(1).replace('\r', '')
            if act_community != exp_community:
                raise Exception("Community value for prefix {} mismatching.Exp_community: {},"
                                "Actual_community: {}".format(prefix, exp_community, act_community))
            actual_data.update({route.group(1): act_community})
        self.step.genInfo("Community verification successful for the prefixes: {}".format(actual_data))

    @retry((AssertionError, AttributeError), delay=5, tries=4)
    def VerifyVrBgpNexthop(self, vr, prefixes, nexthop):
        """
        To verify nexthop ip for the IPv6 bgp routes in VR.
        """
        cmd = "show bgp ipv6 unicast"
        response = vr['vr_sess'].execute(cmd)
        self.step.genInfo("Response: {}".format(response))
        pattern = (r'((\d+::)(\d+\/\d+|\/\d+))\s+(\d+::\d+)')
        res = re.findall(pattern, response)
        res = [(val[0], val[3]) for val in res]
        actual_data = dict(res)
        assert_true(all([False if prefix not in actual_data.keys() else True for prefix in prefixes]),
                    "actual_prefixes: {}, \n exp_prefixes:{}".format(actual_data.keys(), prefixes))
        assert_true(all([True if actual_data.get(prefix) == nexthop else False for prefix in prefixes]),
                    "actual_data: {}, \n exp_nhop: {}".format(actual_data, nexthop))

    @retry((AssertionError, AttributeError), delay=5, tries=4)
    def VerifyVrBgpLocalPreference(self, vr, prefixes, local_pref):
        """
        To verify local preference for the IPv6 bgp routes in VR.
        """
        cmd = "show bgp ipv6 unicast"
        response = vr['vr_sess'].execute(cmd)
        self.step.genInfo("Response: {}".format(response))
        pattern = (r'((\d+::)(\d+\/\d+|\/\d+))\s+(\d+::\d+)\s+\d+\s+(\d+)')
        res = re.findall(pattern, response)
        res = [(val[0], val[4]) for val in res]
        actual_data = dict(res)
        assert_true(all([False if prefix not in actual_data.keys() else True for prefix in prefixes]),
                    "actual_prefixes: {}, \n exp_prefixes:{}".format(actual_data.keys(), prefixes))
        assert_true(all([True if actual_data.get(prefix) == local_pref else False for prefix in prefixes]),
                    "actual_data: {}, \n exp_local_preference:: {}".format(actual_data, local_pref))

    @retry((AssertionError, AttributeError), delay=5, tries=4)
    def VerifyVrBgpAsPath(self, vr, prefixes, as_prepend, peer_asn, src_asn="", rt_type="local"):
        """
        To verify as path for the IPv6 bgp routes in VR.
        """
        self.step.genStep("Verifying as_path for prefixes {}".format(prefixes))
        cmd = "show bgp ipv6 unicast"
        response = vr['vr_sess'].execute(cmd)
        exp_aspath = [peer_asn for i in range(0, as_prepend)]
        if src_asn != "":
            exp_aspath = " ".join(exp_aspath)+' '+peer_asn+' '+src_asn
        else:
            exp_aspath = " ".join(exp_aspath) + ' ' + peer_asn
        self.step.genInfo("Expected as path is: {}".format(exp_aspath))
        self.step.genInfo("Response: {}".format(response))
        # pattern = r'((\d+::)(\d+\/\d+|\/\d+))\s*\S*\s*\d+\s((\S+\s)*)'
        # pattern = r'((\d+::)(\d+\/\d+|\/\d+))\s*\S*\s*\d+\s((\S+\s){1,11}\S+)'
        if rt_type == "local":
            pattern = (r'((\d+::)(\d+\/\d+|\/\d+))(\s*\S*){2}\s((\d+\s){1,13})')
        else:
            pattern = (r'((\d+::)(\d+\/\d+|\/\d+))(\s*\S*){3}\s((\d+\s){1,13})')
        res = re.findall(pattern, response)
        res = [(val[0], val[4].strip()) for val in res]
        actual_data = dict(res)
        assert_true(all([False if prefix not in actual_data.keys() else True for prefix in prefixes]),
                    "actual_prefixes: {}, \n exp_prefixes:{}".format(actual_data.keys(), prefixes))
        assert_true(all([True if actual_data.get(prefix) == exp_aspath else False for prefix in prefixes]),
                    "actual_data: {}, \n exp_as_path: {}".format(actual_data, exp_aspath))

    def config_loopback_on_sp(self, sp, loopback_name="lo0", ip="", mask=32, vrf_id=None, vrf="Default", label="", zone_id=None, zone="Default"):
        if vrf_id is None:
            vrf_id = self.get_segment_id(segment=vrf)
        if zone_id is None:
            zone_id = self.get_zone_id_vrf(segment_name=vrf, zone_name=zone)
        json_data = {"admin": True,
                     "gms_marked": False,
                     "ipaddr": ip,
                     "label": label,
                     "nmask": mask,
                     "vrf_id": vrf_id,
                     "zone": zone_id}
        rest_url = RestURL.LOOPBACK + "/%s" % loopback_name
        appliancePostBySp(rest_url, json_data, sp)

    def delete_loopback_on_sp(self, sp, loopback_name="lo0"):
        rest_url = RestURL.LOOPBACK + "/%s" % loopback_name
        try:
            applianceRestDeleteBySp(rest_url, sp)
        except Exception as e:
            logging.info("Exception while deleting loopback %s on appliance %s" %
                         (loopback_name, self.sp1['name']))

    def verify_rtm_rib(self, sp, prefixes, nexthop=None):
        output = sp.execute("show rtm rib ipv6")
        for prefix in prefixes:
            flag = False
            for line in output.split("\n"):
                if prefix in line and nexthop in line:
                    flag = True
                    break
            assert_true(flag, "%s route with nexthop %s not found in 'sh rtm rib' output" % (prefix, nexthop))

    def verify_route_adverised_to_neighbor(self, sp, neighbor_ip, prefixes):
        cmd =  'show bgp segment 0 neighbor %s advertised-routes' % neighbor_ip
        output = sp.execute(cmd)
        for prefix in prefixes:
            flag = False
            for line in output.split("\n"):
                if prefix in line:
                    flag = True
                    break
            assert_true(flag, "%s route not advertised to neighbor %s" % (prefix, neighbor_ip))

