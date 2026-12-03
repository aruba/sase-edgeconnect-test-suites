import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
#from api.common.gms_apmgm_dependency import *
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp


class VxoaSubnetShareRouteMapAnyOspfVrfTemp(SystemVxoaVRFTemp):
    """
    This is a template for route map subnet share any ospf protocol default and VRF UI testcases
    author: gboga
    """

    def setUp(self):
        self.vrf_init()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.default_segment = self.drive_data['all_segments'][0]
        self.red_segment = self.drive_data['all_segments'][1]
        self.default_segment_id = self.get_segment_id(self.default_segment)
        self.red_segment_id = self.get_segment_id(self.red_segment)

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

    def deleteAreas(self, sp, segment='Default', areas=[]):
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_CONFIG_AREAS % segment_id, sp)
        if not rest_data[segment_id]:
            self.step.genInfo('No areas present.')
            return
        if areas:
            self.step.genStep('Deleting the areas "%s" on the %s segment on the appliance %s.' % (areas, segment, sp['name']))
            for area in areas:
                rest_data[segment_id].pop(area, None)
        else:
            self.step.genStep('Deleting all the Areas on the %s segment on the appliance %s.' % (segment, sp['name']))
            rest_data[segment_id] = {}
        appliancePostBySp(RestURL.VRF_OSPF_CONFIG_AREAS % segment_id, rest_data, sp)

    def configOspf(self, sp, segment='Default', redist_map='default_rtmap_to_ospf', rtr_id=None):
        self.step.genStep('Configure OSPF on the %s segment on the appliance %s.' % (segment, sp['name']))
        if rtr_id is None:
            rtr_id = "%s.%s.%s.%s" % (random.randint(1, 126), random.randint(1, 254), random.randint(1, 254), random.randint(1, 254))
        rest_data = {"redistMapToOSPF": redist_map, "enable": True, "routerId": rtr_id}
        segment_id = self.get_segment_id(segment)
        appliancePostBySp(RestURL.VRF_OSPF_CONFIG_SYSTEM % segment_id, rest_data, sp)

    def addArea(self, sp, segment='Default', area=('0.0.0.0'), area_type=0, redist=True, summary=True, trans_role=0):
        self.step.genStep('Configure OSPF Area %s on the %s segment on the appliance %s' % (area, segment, sp['name']))
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_CONFIG_AREAS % segment_id, sp)
        rest_data[segment_id][area] = {"area_type": area_type, "redist": redist, "summary": summary, "translator_role": trans_role}
        appliancePostBySp(RestURL.VRF_OSPF_CONFIG_AREAS % segment_id, rest_data, sp)

    def addOspfInterface(self, sp, interface, segment='Default', cost=1, area=('0.0.0.0'), auth_key='', md5_pwd='', auth_type='None', comment='',
                         priority=1, transmit_delay=1, retransmit_interval=4, hello_interval=10, dead_interval=40, md5_key=0, admin_status=True):
        data = {
                "cost": cost,
                "area": area,
                "authKey": auth_key,
                "md5Password": md5_pwd,
                "authType": auth_type,
                "comment": comment,
                "priority": priority,
                "transmitDelay": transmit_delay,
                "retransmitInterval": retransmit_interval,
                "helloInterval": hello_interval,
                "deadInterval": dead_interval,
                "md5Key": md5_key,
                "adminStatus": admin_status
              }
        self.step.genStep('Configure OSPF interface "%s" on the %s segment on the appliance %s.' % (interface, segment, sp['name']))
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_CONFIG_INTF % segment_id, sp)
        rest_data[interface] = data
        appliancePostBySp(RestURL.VRF_OSPF_CONFIG_INTF % segment_id, rest_data, sp)

    def configOspfOnVR(self):
        if len(self.ospf_on_vr) > 0:
            for key in self.ospf_on_vr:
                vr_name = self.vrs_names[int(key)]
                vr_sess = self.vrs[int(key)]['vr_sess']
                vr_ospf = self.ospf_on_vr[str(key)]
                self.step.genStep("Configure OSPF on VR: %s" % vr_name)
                configVROSPF(vr_sess, vr_ospf)

    def isOspfNeighborsStateFull(self, sp, segment='Default', neighbors=[], time_out=180):
        self.step.genStep('Check the neighbors "%s" state is full or not on the %s segment on the appliance %s.' % (neighbors, segment, sp['name']))
        neighbors_cnt = len(neighbors)
        full_state = False
        exp_result = ['Full']*neighbors_cnt
        t = 0
        while t <= time_out:
            act_result = self.getOspfNeighborsState(sp, segment, neighbors)
            if exp_result == act_result:
                full_state = True
                break
            else:
                time.sleep(10)
                t += 10
        return full_state

    def getOspfNeighborsState(self, sp, segment='Default', neighbors=[]):
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_NEIGHBOR_STATE % segment_id, sp)
        neighbors_state = []
        if rest_data:
            self.step.genStep('Get the neighbors "%s" state on the %s segment on the appliance %s.' % (neighbors, segment, sp['name']))
            peers = [x for x in rest_data['neighborState'] if x['ip_addr'] in neighbors]
            neighbors_state = [x['neighbor_state'] for x in peers]
        return neighbors_state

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