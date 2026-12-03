import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from testsuites.system.common.OSPF_VR_lib import *
from testsuites.system.common.OSPF_SP_lib import *
from ipaddress import IPv4Interface
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
import re


class SystemVxoaOspfVrf(SystemVxoaVRFTemp):
    """
    This is a template for OSPF testcases
    author: npadala
    """

    def init(self):
        pass

    def setUp(self):
        self.vrf_init()
        self.app_a = self.sps[0]
        self.app_b = self.sps[1]
        self.app_a_session = self.allspsessions[0]
        self.app_b_session = self.allspsessions[1]
        self.segments = self.drive_data['all_segments']
        self.default_segment = self.segments[0]
        self.red_segment = self.segments[1]
        self.green_segment = self.segments[2]
        self.ecva_intfs = self.drive_data['ecva_interfaces']
        self.ecvb_intfs = self.drive_data['ecvb_interfaces']
        self.vr_intfs = self.drive_data['vr_intfs']
        self.ecva_lan_ips = [self.tb_params[x] for x in self.drive_data['ecva_lan_intf_perfv']]
        self.ecva_wan_ips = [self.tb_params[x] for x in self.drive_data['ecva_wan_intf_perfv']]
        self.ecvb_lan_ips = [self.tb_params[x] for x in self.drive_data['ecvb_lan_intf_perfv']]
        self.ecvb_wan_ips = [self.tb_params[x] for x in self.drive_data['ecvb_wan_intf_perfv']]
        self.ecva_lan_nw_ids = ['.'.join(x.split('.')[:-1] + ['0']) for x in self.ecva_lan_ips]
        self.ecva_wan_nw_ids = ['.'.join(x.split('.')[:-1] + ['0']) for x in self.ecva_wan_ips]
        self.ecvb_lan_nw_ids = ['.'.join(x.split('.')[:-1] + ['0']) for x in self.ecvb_lan_ips]
        self.ecvb_wan_nw_ids = ['.'.join(x.split('.')[:-1] + ['0']) for x in self.ecvb_wan_ips]
        self.app_b_default_seg_static_rts = self.drive_data['ecvb_def_seg_static_rts']
        self.app_b_red_seg_static_rts = self.drive_data['ecvb_red_seg_static_rts']
        self.app_b_green_seg_static_rts = self.drive_data['ecvb_green_seg_static_rts']
        self.tb_vrs = self.drive_data['vrs']
        self.vr_g1_ips = [self.tb_params[x + '-G1'] for x in self.tb_vrs]
        self.vr_g2_ips = [self.tb_params[x + '-G2'] for x in self.tb_vrs]
        self.vr4_static_rts = self.drive_data['vr4_static_routes']
        self.vr5_static_rts = self.drive_data['vr5_static_routes']
        self.vr6_static_rts = self.drive_data['vr6_static_routes']
        self.vr7_static_rts = self.drive_data['vr7_static_routes']
        self.vr9_static_rts = self.drive_data['vr9_static_routes']
        self.loopbacks = self.drive_data['vr_loopbacks']
        self.vr4_lo_ips = self.drive_data['vr4_lo_ip']
        self.vr5_lo_ips = self.drive_data['vr5_lo_ip']
        self.vr6_lo_ips = self.drive_data['vr6_lo_ip']
        self.vr7_lo_ips = self.drive_data['vr7_lo_ip']
        self.vr8_lo_ips = self.drive_data['vr8_lo_ip']
        self.vr9_lo_ips = self.drive_data['vr9_lo_ip']
        self.vr10_lo_ips = self.drive_data['vr10_lo_ip']
        self.rt_tag_default_segment = self.drive_data['rt_tag_default_segment'][0]
        self.rt_tag_red_segment = self.drive_data['rt_tag_red_segment'][0]
        self.tgb_eth_ips = [self.tb_params[x] for x in self.drive_data['tgb_eth_perfv']]
        self.vrs_and_nh_in_default_segment = [(self.tb_vrs[3], self.tgb_eth_ips[1]), (self.tb_vrs[6], self.vr_g1_ips[7]), (self.tb_vrs[7], self.tgb_eth_ips[3])]  # VR4, VR7, VR8
        self.vrs_and_nh_in_red_segment = [(self.tb_vrs[4], self.vr_g1_ips[5]), (self.tb_vrs[5], self.tgb_eth_ips[2]), (self.tb_vrs[8], self.vr_g1_ips[9])]  # VR5, VR6, VR9
        self.default_seg_ospf_rtmap = self.drive_data['ospf_rtmap'][0]
        self.red_seg_ospf_rtmap = self.drive_data['ospf_rtmap'][1]
        self.default_seg_subsh_rtmap = self.drive_data['subsh_rtmap'][0]
        self.red_seg_subsh_rtmap = self.drive_data['subsh_rtmap'][1]
        self.vr_names = None
        self.vrs = None
        self.ospf_on_vr = None
        self.ospf_wildcard_mask = ('0.0.0.255')
        self.ospf_area = 0
        self.ospf_proc_id = 1
        self.beyond_9200 = compareApplianceVersion(self.allspsessions[0], (lab_credentials.get('ip_0412')))
        self.init()
        if self.vrs:
            for vr in self.vrs:
                vr['vr_sess'].execute("terminal length 0")
        self.step.genInfo("Completed Initial setup")

    def configOspf(self, sp, segment='Default', redist_map='default_rtmap_to_ospf', rtr_id=None, opaque_enable=True,
                   gms=False):
        self.step.genStep('Configure OSPF on the %s segment on the appliance %s.' % (segment, sp['name']))
        if rtr_id is None:
            rtr_id = "%s.%s.%s.%s" % (random.randint(1, 126), random.randint(1, 254), random.randint(1, 254), random.randint(1, 254))
        rest_data = {"redistMapToOSPF": redist_map, "enable": True, "routerId": rtr_id, "opaque_enable": opaque_enable}
        segment_id = self.get_segment_id(segment)
        if not gms:
            appliancePostBySp(RestURL.VRF_OSPF_CONFIG_SYSTEM % segment_id, rest_data, sp)
        else:
            nepk = self.getAllApplianceID([sp])
            postGmsRestSession(GmsRestURL.OSPF_CONFIG_VRF % (nepk[0], segment_id), rest_data)

    def getOspfconfig(self, sp, segment='Default'):
        self.step.genStep('Get OSPF configuration on the %s segment on the appliance %s.' % (segment, sp['name']))
        segment_id = self.get_segment_id(segment)
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_CONFIG_SYSTEM % segment_id, sp)
        return rest_data

    def disableOspf(self, sp, segment='Default', del_areas_intf=True):
        if del_areas_intf:
            self.deleteOspfInterface(sp, segment)
            self.deleteAreas(sp, segment)
        segment_id = self.get_segment_id(segment)
        self.step.genStep('Disable OSPF on the %s segment on the appliance %s.' % (segment, sp['name']))
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_CONFIG_SYSTEM % segment_id, sp)
        rest_data['enable'] = False
        if 'routerId' not in list(rest_data.keys()):
            rest_data['routerId'] = ('0.0.0.0')
        appliancePostBySp(RestURL.VRF_OSPF_CONFIG_SYSTEM % segment_id, rest_data, sp)

    def addArea(self, sp, segment='Default', area=('0.0.0.0'), area_type=0, redist=True, summary=True, trans_role=0):
        self.step.genStep('Configure OSPF Area %s on the %s segment on the appliance %s' % (area, segment, sp['name']))
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_CONFIG_AREAS % segment_id, sp)
        rest_data[segment_id][area] = {"area_type": area_type, "redist": redist, "summary": summary, "translator_role": trans_role}
        appliancePostBySp(RestURL.VRF_OSPF_CONFIG_AREAS % segment_id, rest_data, sp)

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
            self.step.genInfo('Get the neighbors "%s" state on the %s segment on the appliance %s.' % (neighbors, segment, sp['name']))
            peers = [x for x in rest_data['neighborState'] if x['ip_addr'] in neighbors]
            neighbors_state = [x['neighbor_state'] for x in peers]
        return neighbors_state

    def configOspfOnVR(self):
        if len(self.ospf_on_vr) > 0:
            for key in self.ospf_on_vr:
                vr_name = self.vr_names[int(key)]
                vr_sess = self.vrs[int(key)]['vr_sess']
                vr_ospf = self.ospf_on_vr[str(key)]
                self.step.genStep("Configure OSPF on VR: %s" % vr_name)
                configVROSPF(vr_sess, vr_ospf)

    def removeOspfOnVRs(self):
        for vr in self.vrs:
            removeVRBGPOSPF(vr['vr_sess'], rm_type='ospf')

    def verifySpOspfRoutes(self, sp, segment='Default', exp_routes=[]):
        self.step.genStep('Verifying OSPF routes on the appliance %s.' % sp['name'])
        act_routes = self.getSpOspfRoutes(sp, segment, full_details=False)
        assert_true(all([True if x in act_routes else False for x in exp_routes]), 'Expected OSPF routes are missing on the appliance %s.' % sp['name'])

    def getSpOspfRoutes(self, sp, segment='Default', full_details=False):
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_SUBNETS3_ALL % segment_id, sp)
        ospf_data = [x['state'] for x in rest_data['subnets']['entries'] if x['state']['learned_ospf']]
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

    def verifySpToSpOspfRedist(self, sending_sp, receiving_sp, segment='Default'):
        self.step.genStep('Verify the appliance %s sends its learned OSPF routes to its peer appliance %s via SD-Wan on %s segment.' % (sending_sp['name'], receiving_sp['name'], segment))
        ospf_rts_on_sending_sp = sorted(list(set(self.getSpOspfRoutes(sending_sp, segment))))
        ospf_rts_on_receiving_sp = sorted(list(set(self.getSpOspfRoutes(receiving_sp, segment))))
        self.step.genInfo('OSPF routes on the appliance %s are %s, OSPF routes via SD-Wan on the appliance %s are %s.' % (sending_sp['name'], ospf_rts_on_sending_sp, receiving_sp['name'], ospf_rts_on_receiving_sp))
        assert_equal(ospf_rts_on_sending_sp, ospf_rts_on_receiving_sp, "All the OSPF routes are not redistributed from %s to %s." % (sending_sp['name'], receiving_sp['name']))

    def verifyVrOspfRoutes(self, vr, exp_routes=[]):
        self.step.genStep('Verifying OSPF routes on the VR %s.' % vr['name'])
        act_routes = self.getVrOspfRoutes(vr['vr_sess'], full_details=False)
        act_routes = [x.split('/')[0] for x in act_routes]
        assert_true(all([True if x in act_routes else False for x in exp_routes]), 'Expected OSPF routes %s are missing on the VR %s.' % (exp_routes, vr['name']))

    def getVrOspfRoutes(self, vr_sess, full_details=False):
        o = vr_sess.execute('sh ip route ospf').split('\n')
        ospf_routes = [v for v in o if re.search('O \w+\s+\d+.\d+.\d+.\d+', v)]
        routes = []
        if full_details:
            details_list = ['code', 'prefix', 'distance', 'metric', 'tag']
            for route in ospf_routes:
                details = route.split()
                prefix = details[2].split('/')[0]
                distance, metric = details[3][1:-1].split('/')
                o = vr_sess.execute('sh ip route %s' % prefix)
                search_grps = re.search('Route tag (\d+)', o, re.IGNORECASE)
                try:
                    tag = search_grps.group(1)
                except Exception as e:
                    tag = None
                route_details = [details[1], prefix, distance, metric, tag]
                routes.append(dict(list(zip(details_list, route_details))))
        else:
            for route in ospf_routes:
                routes.append(route.split()[2])
        return routes

    def getVrBgpRoutes(self, vr_sess, full_details=False):
        o = vr_sess.execute('sh ip route bgp').split('\n')
        bgp_routes = [v for v in o if re.search('B\s+\d+.\d+.\d+.\d+', v)]
        routes = []
        if full_details:
            details_list = ['prefix', 'admin_distance', 'metric']
            for route in bgp_routes:
                details = route.split()
                prefix = details[1].split('/')[0]
                admin_distance, metric = details[2][1:-1].split('/')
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

    def verifySpBgpRoutes(self, sp, segment='Default', exp_routes=[]):
        self.step.genStep('Verifying BGP routes on the appliance %s.' % sp['name'])
        act_routes = self.getSpBgpRoutes(sp, segment, full_details=False)
        assert_true(all(map(lambda x: True if x in act_routes else False, exp_routes)), 'Expected BGP routes are missing on the appliance %s.' % sp['name'])

    def confHelloDeadIntervalsInVR(self, vr_sess, hello_interval=10, dead_interval=40, interface='GigabitEthernet1'):
        commands = ['config t', 'interface %s' % interface, 'ip ospf hello-interval %s' % hello_interval, 'ip ospf dead-interval %s' % dead_interval, 'exit', 'exit']
        for command in commands:
            vr_sess.execute(command)

    def verifyInterAreaRoutesInVr(self, vr, exp_ia_rts=[]):
        self.step.genStep('Verify inter area ospf routes on the vr: %s.' % vr['name'])
        ospf_rts = self.getVrOspfRoutes(vr['vr_sess'], full_details=True)
        ospf_ia_rts = [x for x in ospf_rts if x['code'] == 'IA' and x['prefix'].split('/')[0] in exp_ia_rts]
        assert_equal(len(ospf_ia_rts), len(exp_ia_rts), 'One or more expected ospf inter area routes from the list %s are missing in %s' % (exp_ia_rts, vr['name']))

    def rebootAppliance(self, sp_sess, wait_time=30):
        self.step.genStep("Reboot the appliance %s." % sp_sess.hostname)
        sp_sess.execute("write memory")
        sp_sess.execute("reboot")

        session.waitForAppliancesToReboot([sp_sess])
        sp_sess.close()
        self.step.genInfo("Sleep %s seconds." % wait_time)
        time.sleep(wait_time)

    def configBgp(self, sp, segment='Default', asn=100, rtr_id=(lab_credentials.get('ip_0013')), graceful_restart=False, max_restart_time=120,
                  stale_path_time=150, as_path_propagate=False, enable_gms_marked=False):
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
                       rtmap_outbound='default_rtmap_bgp_outbound_br', keep_alive_timer=30, hold_timer=90, md5_passwd='', gms_marked=False, directly_connected=True):
        self.step.genStep('Adding BGP peer %s on the %s segment on the appliance %s.' % (peer_ip, segment, sp['name']))
        segment_id = self.get_segment_id(segment)
        rest_data = applianceGetBySp(RestURL.VRF_BGP_CONFIG_NEIGHBOR % segment_id, sp)
        new_peer_data = {
                            "self": peer_ip,
                            "enable": enable,
                            "gms_marked": gms_marked,
                            "hold": hold_timer,
                            "ka": keep_alive_timer,
                            "lcl_interface": local_interface,
                            "next_hop_self": next_hop_self,
                            "password": md5_passwd,
                            "remote_as": peer_asn,
                            "rtmap_inbound": rtmap_inbound,
                            "rtmap_outbound": rtmap_outbound,
                            "type": peer_type
                           }
        if self.beyond_9200:
            new_peer_data["directly_connected"] = directly_connected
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

    def configBgpOnVR(self, vr, neighbor, vr_asn=100, remote_as=100, redistribute=['connected', 'static'], password='', redist_internal=False):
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
        if redist_internal:
            vr_session.execute("bgp redistribute-internal")
        vr_session.execute("bgp log-neighbor-changes")
        vr_session.execute("ip bgp-community new-format")
        vr_session.execute("end")
        vr_session.execute("write mem")
        time.sleep(5)

    def confStaticRtsInVr(self, remove=False):
        tags = [self.rt_tag_default_segment, self.rt_tag_red_segment]
        for i, data in enumerate([self.vrs_and_nh_in_default_segment, self.vrs_and_nh_in_red_segment]):
            for vr_data in data:
                vr_info = createSpecificVRInfo([vr_data[0]])[0]
                vr_sess = vr_info['vr_sess']
                next_hop = vr_data[1]
                res = re.search(r'VR(\d+)', vr_data[0].upper())
                vr_num = res.group(1)
                rts_to_add = self.drive_data['vr' + vr_num + '_static_routes']
                vr_sess.execute('conf t')
                for rt in rts_to_add:
                    intf = IPv4Interface(str(rt))
                    ip = str(intf.ip)
                    ip_mask = str(intf.netmask)
                    vr_sess.execute('no ip route %s %s' % (ip, ip_mask))
                    if not remove:
                        self.step.genInfo('Adding static route %s in vr: %s' % (ip, vr_info['name']))
                        vr_sess.execute('ip route %s %s %s tag %s' % (ip, ip_mask, next_hop, tags[i]))
                vr_sess.execute('end')
                vr_sess.execute('write memory')

    def addStaticRoutesOnSp(self, sp, segment="Default", prefixes=[], nexthop=("0.0.0.0"), interface="default", metric=50, dir="ANY", comment=''):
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

    def createLoopbackAndAddIPsInVR(self, vr, loopbacks=[], lo_ips=[[]]):
        """
        e.g: loopbacks: ['0', '1', '2'],
             lo_ips: [['<redacted-ip>'], ['<redacted-ip>'], ['<redacted-ip>']]
        """
        vr_sess = vr['vr_sess']
        self.step.genStep('Creating loopbacks %s on the vr: %s.' %(loopbacks, vr['name']))
        vr_sess.execute('conf t')
        for cnt, loopback in enumerate(loopbacks):
            vr_sess.execute('no interface loopback %s' % loopback)
            vr_sess.execute('interface loopback %s' % loopback)
            if lo_ips[cnt]:
                self.step.genStep('Addding ips %s on the loopback %s on the vr: %s.' % (lo_ips[cnt], loopbacks[cnt], vr['name']))
                for ip in lo_ips[cnt]:
                    intf = IPv4Interface(str(ip))
                    ip_mask = str(intf.netmask)
                    vr_sess.execute('ip address %s %s' % (ip, ip_mask))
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

    def ConfigOSPF_rtmap(self, appliance, data):
        self.step.genInfo(data)
        o = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_OSPF_OUT, data, appliance)
        logging.info("{}".format(o))
        return True

    def tearDown(self):
        try:
            self.removeOspfOnVRs()
            for segment in self.segments:
                self.disableOspf(self.app_b, segment)
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def VerifyOSPF_opaque_support(self, sp_sess, segment, **kwargs):
        result = []
        rtr_id = kwargs.get("rtr_id", None)
        area = kwargs.get("area", "0")
        segment_id = self.get_segment_id(segment)
        pattern = r'\s+((\d+\.){3}\d+)\s+(\d+)\s+Opaque Area'
        self.step.genStep("Verify OSPF opaque area in the appliance")
        data = sp_sess.execute("show ospf segment {} lsdb".format(segment_id))
        self.step.genInfo(data)
        actual_data = re.findall(pattern, data)
        if len(actual_data) != 0:
            [result.append(True) if (data[0] == rtr_id and data[2] == area) else result.append(False) for data in actual_data]
        else:
            result.append(False)
        return result

    def getAllApplianceID(self, sps):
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

