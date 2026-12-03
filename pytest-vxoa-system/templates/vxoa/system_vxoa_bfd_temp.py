# SP: Method to Enable BFD globally
# SP: Methods to Config OSPF - while adding ospf interface bfd should be enabled 

# VR: Methods to configure bfd and ospf

import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.appliancerestsession import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
from api.common.vrcli import *
import pprint

import ipaddress
# import re
# from __future__ import unicode_literals


class SystemVxoaVrfBfdTemp(SystemVxoaVRFTemp, FlowsHelpers):
    """
    This is a template for bfd feature testcases.
    author: lab_user
    """
    def init(self):
        pass

    def setUp(self):
        self.vrf_init()
        self.interfaces = {}
        self.labels = {}
        self.vrfs = {}
        self.gms_rest = GmsRest()
        self.sps = ApMgmGlobals.getallAppliance()
        logging.info(self.sps)
        self.sp_names= self.drive_data['sp_names']
        self.sp1_name = self.sp_names[0]
        self.sp2_name = self.sp_names[1]
        for i in range(len(self.sps)):
            if self.sps[i]['name'] == self.sp1_name:
                self.sp1 = self.sps[i]
            elif self.sps[i]['name'] == self.sp2_name:
                self.sp2 = self.sps[i]

        self.spsessions = [ApplianceSession(x) for x in [self.sp1, self.sp2]]
        self.sp1session = self.spsessions[0]
        self.sp2session = self.spsessions[1]

        self.BIO1 = self.drive_data["BIO"][0]
        for sp in self.sps:
            self.interfaces[sp['name']] = self.drive_data['%s_dep_interfaces' % sp['name']]
            self.labels[sp['name']] = self.drive_data['%s_dep_labels' % sp['name']]
            self.vrfs[sp['name']] = self.drive_data['%s_dep_vrfs' % sp['name']]
        self.zones = self.drive_data['dep_zones']
        self.fwmodes = self.drive_data['dep_fwmodes']
        self.redistmaps = self.drive_data['redistmaps']

        self.default_vrf = "Default"
        self.red_vrf = self.drive_data['all_segments'][0]
        self.blue_vrf = self.drive_data['all_segments'][1]

        self.rtmaps = {}
        self.rtmaps = {self.default_vrf: self.redistmaps[0], self.red_vrf: self.redistmaps[1], self.blue_vrf: self.redistmaps[2]}
        self.rtmap_default = self.rtmaps[self.default_vrf]
        self.rtmap_red = self.rtmaps[self.red_vrf]
        self.rtmap_blue = self.rtmaps[self.blue_vrf]

        self.sp1_lo0_ip = self.drive_data['sp1_lo0_ip'][0]
        self.sp1_lo0_mask = self.drive_data['sp1_lo0_ip'][1]
        self.sp1_lo1_ip = self.drive_data['sp1_lo1_ip'][0]
        self.sp1_lo1_mask = self.drive_data['sp1_lo1_ip'][1]
        self.sp1_lo2_ip = self.drive_data['sp1_lo2_ip'][0]
        self.sp1_lo2_mask = self.drive_data['sp1_lo2_ip'][1]

        self.sp1['vr_names'] = self.drive_data["sp1_vr_names"]
        self.sp2['vr_names'] = self.drive_data["sp2_vr_names"]
        self.sp1_default_vrf_vr = self.sp1['vr_names'][0]
        self.sp1_red_vrf_vr = self.sp1['vr_names'][1]
        self.sp2_default_vrf_vr = self.sp2['vr_names'][0]
        self.sp2_red_vrf_vr = self.sp2['vr_names'][1]
        self.vr_names = self.sp1['vr_names'] + self.sp2['vr_names']
        self.vrs = createSpecificVRInfo(vr_names=self.vr_names)
        self.vr_lbk_ips = {0: [], 1: [], 2: [], 3: [], 4: []}
        for sp in ["sp1", "sp2"]:
            for vrf in ["default", "red", "blue"]:
                key = "%s_%s_vrf_vr_lbk_ips" % (sp, vrf)
                lbk_ips = self.drive_data[key]
                for i in range(5):
                    self.vr_lbk_ips[i].append(lbk_ips[i])
      
        self.default_bgp_rtmap_in = "default_rtmap_bgp_inbound_br"
        self.default_bgp_rtmap_out = "default_rtmap_bgp_outbound_br"
        self.red_bgp_rtmap_in = "red_rtmap_bgp_inbound_br"
        self.red_bgp_rtmap_out = "red_rtmap_bgp_outbound_br"
        self.blue_bgp_rtmap_in = "blue_rtmap_bgp_inbound_br"
        self.blue_bgp_rtmap_out = "blue_rtmap_bgp_outbound_br"

        self.default_ospf_rtmap = "default_rtmap_to_ospf"
        self.red_ospf_rtmap = "red_rtmap_to_ospf"
        self.blue_ospf_rtmap = "blue_rtmap_to_ospf"

        self.sp1_intf_to_default_vrf_vr = self.drive_data['sp1_intf_to_default_vrf_vr'][0]
        self.default_vrf_vr_intf_to_sp1 = self.drive_data['default_vrf_vr_intf_to_sp1'][0]
        self.sp1_intf_to_red_vrf_vr = self.drive_data['sp1_intf_to_red_vrf_vr'][0]
        self.red_vrf_vr_intf_to_sp1 = self.drive_data['red_vrf_vr_intf_to_sp1'][0]
        self.sp1_intf_to_blue_vrf_vr = self.drive_data['sp1_intf_to_blue_vrf_vr'][0]
        self.blue_vrf_vr_intf_to_sp1 = self.drive_data['blue_vrf_vr_intf_to_sp1'][0]

        self.sp1_intf_to_default_vrf_vr_ip = self.drive_data['sp1_intf_to_default_vrf_vr_ip'][0]
        self.sp1_intf_to_red_vrf_vr_ip = self.drive_data['sp1_intf_to_red_vrf_vr_ip'][0]
        self.sp1_intf_to_blue_vrf_vr_ip = self.drive_data['sp1_intf_to_blue_vrf_vr_ip'][0]
        self.default_vrf_vr_intf_to_sp1_ip = self.drive_data['default_vrf_vr_intf_to_sp1_ip'][0]
        self.red_vrf_vr_intf_to_sp1_ip = self.drive_data['red_vrf_vr_intf_to_sp1_ip'][0]
        self.blue_vrf_vr_intf_to_sp1_ip = self.drive_data['blue_vrf_vr_intf_to_sp1_ip'][0]

        self.mask_32bit = ("255.255.255.255")
        self.prefixlength_32bit = "32"
        self.beyond9600 = compareApplianceVersion(self.spsessions[1], (lab_credentials.get('ip_0444')))

 
        self.init()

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

    def verify_global_bfd_config(self, sp, segment="Default", enable=True, min_tx=300, min_rx=300, multiplier=3):
        segment_id = self.get_segment_id(segment=segment)
        rest_url = RestURL.BFD_CONFIG % segment_id
        rest_data = applianceGetBySp(rest_url, sp)
        logging.info(rest_data)
        actual_enable = rest_data['enable']
        actual_min_tx = rest_data['minTxInterval']
        actual_min_rx = rest_data['minRxInterval']
        actual_multiplier = rest_data['detectMultiplier']
        assert_true(actual_enable == enable, "BFD global state for segment %s is incorrect; actual:%s, expected:%s" 
                            % (segment, actual_enable, enable))
        assert_true(actual_min_tx == min_tx, "Min Tx Interval is not set correctly for segment %s; actual:%s, expected:%s" 
                            % (segment, actual_min_tx, min_tx))
        assert_true(actual_min_rx == min_rx, "Min Rx Interval is not set correctly for segment %s; actual:%s, expected:%s" 
                            % (segment, actual_min_rx, min_rx))
        assert_true(actual_multiplier == multiplier,
                    "Threshold/Multiplier is not set correctly for segment %s; actual:%s, expected:%s"
                    % (segment, actual_multiplier, multiplier))
 
    def enable_ospf_sp(self, sp, segment='Default', rtr_id=None, redist_map=None):
        if rtr_id is None:
            rtr_id = "%s.%s.%s.%s" % (random.randint(1, 126), random.randint(1, 254), random.randint(1, 254), random.randint(1, 254))
        rest_data = {"redistMapToOSPF": redist_map, "enable": True, "routerId": rtr_id}
        segment_id = self.get_segment_id(segment)
        ret_val = appliancePostBySp(RestURL.VRF_OSPF_CONFIG_SYSTEM % segment_id, rest_data, sp)
        self.step.genInfo("{}".format(ret_val))

    def add_ospf_area_sp(self, sp, segment='Default', area=('0.0.0.0'), area_type=0, redist=True, summary=True, trans_role=0):
        self.step.genStep('Configure OSPF Area %s on the %s segment on the appliance %s' % (area, segment, sp['name']))
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_CONFIG_AREAS % segment_id, sp)
        rest_data[segment_id][area] = {"area_type": area_type, "redist": redist, "summary": summary, "translator_role": trans_role}
        ret_val = appliancePostBySp(RestURL.VRF_OSPF_CONFIG_AREAS % segment_id, rest_data, sp)
        self.step.genInfo("{}".format(ret_val))

    def config_ospf_intfs_sp(self, sp, interface, segment='Default', cost=1, area=('0.0.0.0'), auth_key='', md5_pwd='',
                             auth_type='None', comment='', priority=1, transmit_delay=1, retransmit_interval=4,
                            hello_interval=10, dead_interval=40, md5_key=0, admin_status=True, bfd=True):
        data = {
            "cost": cost,
            "area": area,
            "authKey": auth_key,
            "md5Password": md5_pwd,
            "authType": auth_type,
            "bfdDesired": bfd,
            "comment": comment,
            "priority": priority,
            "transmitDelay": transmit_delay,
            "retransmitInterval": retransmit_interval,
            "helloInterval": hello_interval,
            "deadInterval": dead_interval,
            "md5Key": md5_key,
            "adminStatus": admin_status
        }
        self.step.genStep('Configure OSPF interface "%s" on the %s segment on the appliance %s.' % (
        interface, segment, sp['name']))
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_CONFIG_INTF % segment_id, sp)
        rest_data[interface] = data
        time.sleep(2)    # Adding 2 second wait as sometimes below config is failing
        ret_val = appliancePostBySp(RestURL.VRF_OSPF_CONFIG_INTF % segment_id, rest_data, sp)
        self.step.genInfo("{}".format(ret_val))

    def enable_bfd_on_intf(self, sp, interface, segment="Default", enable=True):
        segment_id = str(self.get_segment_id(segment))        
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_CONFIG_INTF % segment_id, sp)
        logging.info(rest_data)
        rest_data[interface]["bfdDesired"] = enable
        ret_val = appliancePostBySp(RestURL.VRF_OSPF_CONFIG_INTF % segment_id, rest_data, sp)
        self.step.genInfo("{}".format(ret_val))

    def config_ospf_vr(self, vrsession, config=None):
        """
        :param vrsession:
        :param config: dictionary of ospf config
        :return: None
        """

        cmd_list = ["conf t", "no router ospf %s" % config['process_id']]
        for cmd in cmd_list:
            vrsession.execute(cmd)
        time.sleep(1)
        vrsession.execute('router ospf %s' % config['process_id'])
        vrsession.execute('router-id %s' % config['router_id'])
        for type in config['redistribute']:
            vrsession.execute("redistribute %s subnets" % type)
        for nw in config['networks']:
            vrsession.execute("network %s %s area %s" % (nw[0], nw[1], nw[2]))
        vrsession.execute("end")

    def config_bfd_vr(self, vrsession, intf_list=None, ospf_pr=None, interval=300, min_rx=300, multiplier=3):
        self.step.genStep("Configure bfd on VR %s" % vrsession.session['name'])
        self.step.genInfo("intf_list = %s, ospf_pr = %s, interval = %s, min_rx = %s, multiplier = %s" 
                            % (intf_list, ospf_pr, interval, min_rx, multiplier))
        cmd_list = ['conf t']
        for intf in intf_list:
            cmd_list.append("interface %s" % intf)
            #cmd_list.append("ip ospf bfd strict-mode")
            cmd_list.append("bfd interval %s min_rx %s multiplier %s" % (interval, min_rx, multiplier))
        cmd_list.append("router ospf %s" % ospf_pr)
        cmd_list.append("bfd all-interfaces")
        cmd_list.append("end")
        for cmd in cmd_list:
            vrsession.execute(cmd)

    def unconfig_bfd_vr(self, vrsession, intf_list=None):
        self.step.genStep("Unconfigure bfd on VR %s on interface(s) %s" % (vrsession.session['name'], intf_list))
        cmd_list = ['conf t']
        for intf in intf_list:
            cmd_list.append("interface %s" % intf)
            cmd_list.append("no bfd interval")
            cmd_list.append("no ip ospf bfd strict-mode")
        cmd_list.append("end")
        for cmd in cmd_list:
            vrsession.execute(cmd)

    def verify_bfd_state(self, sp, segment="Default", local_ip=None, remote_ip=None, local_intf=None, state="Up", iterations=10):
        for i in range(iterations):
            url = RestURL.BFD_STATE
            rest_data = applianceGetBySp(url, sp)
            logging.info("bfd state information: %s" % rest_data)
            vrf_id = self.get_segment_id(segment=segment)
            session_found = False
            for session in rest_data["bfdSessions"]:
                actual_vrf_id = session['vrfId']
                actual_local_ip = session['localAddress']
                actual_remote_ip = session['remoteAddress']
                actual_interface = session['interface']
                if actual_vrf_id == vrf_id and actual_local_ip == local_ip and \
                   actual_remote_ip == remote_ip and actual_interface == local_intf:
                    session_found = True
                    break
            if state == "Up":
                if session_found:
                    break
            elif state == "Down":
                if not session_found:
                    break
            time.sleep(10)
        if state == "Up":
            assert_true(session_found, "BFD session not as expected")
            return session
        elif state == "Down":
            assert_true(session_found, "BFD session not as expected")

    def unconfig_ospf_on_sp(self, sp):
        url = RestURL.OSPF_CONFIG_SYSTEM
        data = {
                "enable": False,
                "routerId": "",
                "redistMapToOSPF": ""}
        o = appliancePostBySp(url, data, sp)
        self.step.genInfo("{}".format(o))

    def get_ospf_neighbors_state(self, sp, segment='Default', neighbors=[]):
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_NEIGHBOR_STATE % segment_id, sp)
        neighbors_state = []
        if rest_data:
            nbr_state_info = [x for x in rest_data['neighborState'] if x['router_id'] in neighbors]
            neighbors_state = [x['neighbor_state'] for x in nbr_state_info]
        return neighbors_state

    def isOspfNeighborsStateFull(self, sp, segment='Default', neighbors=[], time_out=180):
        self.step.genStep('Check the neighbors %s state is full or not on the %s segment on the appliance %s.' % (neighbors, segment, sp['name']))
        neighbors_cnt = len(neighbors)
        full_state = False
        exp_result = ['Full']*neighbors_cnt
        t = 0
        while t <= time_out:
            act_result = self.get_ospf_neighbors_state(sp, segment, neighbors)
            if exp_result == act_result:
                full_state = True
                break
            else:
                time.sleep(10)
                t += 10
                logging.info("Elapsed time: %s of %s" % (t, time_out))
        return full_state

    def unconfig_ospf_vr(self, vrsession):
        output = vrsession.execute("show running-config | sec ospf")
        remove_ospf_cmd = []
        if "router ospf" in output:
            lines = output.splitlines()
            for line in lines:
                if "router ospf" in line:
                    remove_ospf_cmd.append("no %s" % line)
        if remove_ospf_cmd:
            vrsession.execute("configure terminal")
            for line in remove_ospf_cmd:
                vrsession.execute(line)
            vrsession.execute("end")
            vrsession.execute("write")

    def delete_ospf_interfaces(self, sp, segment='Default', interfaces=[]):
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_CONFIG_INTF % segment_id, sp)
        if not rest_data:
            self.step.genInfo('No interfaces present.')
            return
        if interfaces:
            self.step.genStep('Deleting the OSPF interfaces %s on the %s segment on the appliance %s.' % (interfaces, segment, sp['name']))
            for interface in interfaces:
                rest_data.pop(interface, None)
        else:
            self.step.genStep('Deleting all the OSPF interfaces on the %s segment on the appliance %s.' % (segment, sp['name']))
            rest_data = {}
        appliancePostBySp(RestURL.VRF_OSPF_CONFIG_INTF % segment_id, rest_data, sp)

    def delete_areas(self, sp, segment='Default', areas=[]):
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_CONFIG_AREAS % segment_id, sp)
        if not rest_data[segment_id]:
            self.step.genInfo('No areas present.')
            return
        if areas:
            self.step.genStep('Deleting the areas %s on the %s segment on the appliance %s.' % (areas, segment, sp['name']))
            for area in areas:
                rest_data[segment_id].pop(area, None)
        else:
            self.step.genStep('Deleting all the Areas on the %s segment on the appliance %s.' % (segment, sp['name']))
            rest_data[segment_id] = {}
        appliancePostBySp(RestURL.VRF_OSPF_CONFIG_AREAS % segment_id, rest_data, sp)

    def disable_ospf(self, sp, segment='Default', del_areas_intf=True, interfaces=None, areas=None):
        if del_areas_intf:
            self.delete_ospf_interfaces(sp, segment, interfaces=interfaces)
            self.delete_areas(sp, segment, areas=areas)
        segment_id = self.get_segment_id(segment)
        self.step.genStep('Disable OSPF on the %s segment on the appliance %s.' % (segment, sp['name']))
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_CONFIG_SYSTEM % segment_id, sp)
        rest_data['enable'] = False
        rest_data['routerId'] = ('0.0.0.0')
        appliancePostBySp(RestURL.VRF_OSPF_CONFIG_SYSTEM % segment_id, rest_data, sp)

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

    def disable_vr_paging(self, vrsess):
        vrsess.execute("terminal length 0")

    def config_loopback_on_vr(self, vrsession, lback_name="lo0", lback_ip=""):
        loopback_cli = ["conf t", "interface %s" % lback_name, "no shut", ("ip address %s 255.255.255.255") % lback_ip, "end", "write"]
        for x in loopback_cli:
            vrsession.execute(x)

    def wildcard_conversion(self, subnet_mask):
        wildcard = []
        for x in subnet_mask.split('.'):
            component = 255 - int(x)
            wildcard.append(str(component))
        wildcard = '.'.join(wildcard)
        return wildcard

    def get_intf_ip_mask(self, sp, intf):
        rest_url = RestURL.NETWORK_INTERFACES
        rest_output = applianceGetBySp(rest_url, sp)
        for i in range(len(rest_output['ifInfo'])):
            if rest_output['ifInfo'][i]['ifname'] == intf:
                ip = rest_output['ifInfo'][i]['ipv4']
                mask = rest_output['ifInfo'][i]['ipv4mask']
                return ip, mask

    def derive_nw_from_ip_mask(self, ip, mask):
        intf = ipaddress.IPv4Interface("%s/%s" % (ip, mask))
        return str(intf.network)

    def get_ospf_neighbor_info(self, sp, segment='Default', neighbor=None):
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_NEIGHBOR_STATE % segment_id, sp)
        logging.info(rest_data)
        nbr_state_info = [x for x in rest_data['neighborState'] if x['router_id'] in neighbor]
        return nbr_state_info[0]

    def get_ospf_neighbors_state(self, sp, segment='Default', neighbors=[]):
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_NEIGHBOR_STATE % segment_id, sp)
        logging.info(rest_data)
        neighbors_state = []
        if rest_data:
            nbr_state_info = [x for x in rest_data['neighborState'] if x['router_id'] in neighbors]
            neighbors_state = [x['neighbor_state'] for x in nbr_state_info]
        return neighbors_state

    def isOspfNeighborsStateFull(self, sp, segment='Default', neighbors=[], time_out=180):
        self.step.genStep('Check the neighbors %s state is full or not on the %s segment on the appliance %s.' % (neighbors, segment, sp['name']))
        neighbors_cnt = len(neighbors)
        full_state = False
        exp_result = ['Full']*neighbors_cnt
        t = 0
        while t <= time_out:
            act_result = self.get_ospf_neighbors_state(sp, segment, neighbors)
            if exp_result == act_result:
                full_state = True
                break
            else:
                time.sleep(10)
                t += 10
        return full_state

    def get_bgp_nbr_state(self, sp, segment="Default", nbr_ip=None):
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_BGP_STATE % segment_id, sp)
        logging.info(rest_data)
        if rest_data:
            nbr_state_info = [x for x in rest_data['neighbor']['neighborState'] if x['peer_ip'] == nbr_ip]
            return nbr_state_info[0]

    def create_static_route(self, sp, vrf="Default", subnet="", nhop=("0.0.0.0"), interface="default", metric="50",
                            dir="ANY", gms_marked=False, comment=None, via_cli=False):
        if comment is None:
            comment = "\"\""
        self.step.genInfo("Configure static route for prefix %s in vrf %s on appliance %s with nexthop=%s, interface=%s, "
                          "metric=%s, dir=%s, comment=%s"% (subnet, vrf, sp['name'], nhop, interface, metric, dir, comment))

        if not via_cli:
            vrf_id = self.get_segment_id(segment=vrf)
            rest_url = RestURL.SUBNETS3_CONFIGURED + "/vrfs/" + str(vrf_id)
            logging.info(rest_url)
            existing_configured_subnets = applianceGetBySp(rest_url, sp)
            import pprint
            pprint.pprint(existing_configured_subnets)
            if "prefix" not in existing_configured_subnets:
                existing_configured_subnets = {}
                existing_configured_subnets["prefix"] = {}
            json_data = {
                subnet: {
                    "nhop": {
                        nhop: {
                            "interface": {
                                interface: {
                                    "comment": comment,
                                    "metric": metric,
                                    "dir": dir,
                                    "gms_marked": gms_marked
                                }
                            }
                        }
                    }
                }
            }
            existing_configured_subnets['prefix'].update(json_data)
            json_data = existing_configured_subnets
            rest_url = RestURL.SUBNETS3_CONFIGURED + "/vrfs/" + str(vrf_id)
            appliancePostBySp(rest_url, json_data, sp)
        else:
            for i in range(len(self.spsessions)):
                if self.spsessions[i].hostname == sp['name']:
                    spsession = self.spsessions[i]
                    break
            spsession.execute("subnet %s segment %s nexthop %s interface %s metric %s"
                                                % (subnet, vrf, nhop, interface, metric))
            spsession.execute("subnet %s segment %s nexthop %s interface %s comment %s"
                                        % (subnet, vrf, nhop, interface, comment))
            spsession.execute("subnet %s segment %s nexthop %s interface %s dir %s"
                                        % (subnet, vrf, nhop, interface, dir))


    def config_vr(self, vrsess, cmd_list=""):
        list([vrsess.execute(x) for x in cmd_list])

    def config_bgp_on_vr(self, vrsession, rtr_id="", neighbor="", asn=100, remote_asn=100, networks=None,
                         redist_connected=False, redist_static=False, redist_ospf=False, from_interface="lo0",
                         send_comm=False, comm_type="both", rtmap=False, rtmap_dir="out", bfd=False):
        if networks is None:
            networks = []
        output = vrsession.execute("show running-config | sec bgp")
        remove_bgp_cmd = ""
        if "router bgp" in output:
            lines = output.splitlines()
            for line in lines:
                if "router bgp" in line:
                    remove_bgp_cmd = "no %s" % line
                    break
        vrsession.execute("configure terminal")
        if remove_bgp_cmd != "":
            vrsession.execute(remove_bgp_cmd)
        vrsession.execute("router bgp %d" % asn)
        vrsession.execute("bgp router-id %s" % rtr_id)
        vrsession.execute("bgp log-neighbor-changes")
        if redist_connected:
            vrsession.execute("redistribute connected")
        if redist_static:
            vrsession.execute("redistribute static")
        if redist_ospf:
            vrsession.execute("redistribute ospf")
        vrsession.execute("neighbor %s remote-as %d" % (neighbor, remote_asn))
        if asn != remote_asn:
            vrsession.execute("neighbor %s ebgp-multihop 3" % neighbor)
        vrsession.execute("neighbor %s update-source %s" % (neighbor, from_interface))
        for nw in networks:
            vrsession.execute("network %s mask %s" % (nw[0], nw[1]))
        if send_comm:
            vrsession.execute("neighbor %s send-community %s" % (neighbor, comm_type))
        if rtmap:
            vrsession.execute("neighbor %s route-map %s %s" % (neighbor, rtmap, rtmap_dir))
        if bfd:
            vrsession.execute("neighbor %s fall-over bfd" % neighbor)
        vrsession.execute("end")

    def unconfig_bgp_on_vr(self, vrsession):
        output = vrsession.execute("show running-config | sec bgp")
        remove_bgp_cmd = ""
        if "router bgp" in output:
            lines = output.splitlines()
            for line in lines:
                if "router bgp" in line:
                    remove_bgp_cmd = "no %s" % line
                    break
        vrsession.execute("configure terminal")
        if remove_bgp_cmd != "":
            vrsession.execute(remove_bgp_cmd)
        vrsession.execute("end")

    def config_bgp_on_sp(self, sp, vrfname='Default', **data):
        d={'rtr_id': (lab_credentials.get('ip_2633')), 'graceful_restart_en': 'false', 'enable': 'true', 'enable_gms_marked': 'false', 'max_restart_time': 120, 'log_nbr_msgs': 'true', 'remote_as_path_advertise': 'true', 'asn': 100, 'stale_path_time': 150}
        if data != {}:
            d.update(data)
        vrf_id = self.get_segment_id(vrfname)
        url='bgp/config/vrfs/{}/system'.format(vrf_id)
        o=appliancePostBySp(url, d, sp)
        self.step.genInfo("{}".format(o))

    def config_bgp_neighbor_on_sp(self, sp, vrfname=None, **data):
        if vrfname is None:
            vrfname = "Default"

        if self.beyond9600:
            x = {"bfd_desired": False,
                 "enable": True,
                 "evpn": False,
                 "gms_marked": True,
                 "hold": 90,
                 "ka": 30,
                 "lcl_interface": "any",
                 "next_hop_self": True,
                 "as_override": True,
                 "store_received_routes": True,
                 "password": "",
                 "remote_as": 100,
                 "rtmap_inbound": "default_rtmap_bgp_inbound_br",
                 "rtmap_outbound": "default_rtmap_bgp_outbound_br",
                 "self": (lab_credentials.get('ip_1714')),
                 "type": "Branch"}
        else:
            x={'enable': True, 'rtmap_inbound': 'default_rtmap_bgp_inbound_br', 'import_rtes': True, 'export_map': 4294967295,
               'next_hop_self': False, 'password': '', 'gms_marked': False, 'ka': 30, 'hold': 90, 'in_med': 0, 'lcl_interface': 'any',
               'self': (lab_credentials.get('ip_1714')), 'rtmap_outbound': 'default_rtmap_bgp_outbound_br', 'remote_as': 100, 'type': 'Branch'}
        if data != {}:
            if data.get('n_ip') is not None:
                x.update(data)
                x.update({'self': x['n_ip']})
                del x['n_ip']
            else:
                x.update(data)
        d={}
        d[x['self']]=x
        self.step.genInfo('{}'.format(d))
        vrf_id = self.get_segment_id(vrfname)
        url='bgp/config/vrfs/{}/neighbor'.format(vrf_id)
        o=appliancePostBySp(url, d, sp)
        self.step.genInfo("{}".format(o))

    def unconfig_bgp_neighbor_on_sp(self, sp, vrfname=None, nbr_ip=None):
        if vrfname is None:
            vrfname = "Default"
        vrf_id = self.get_segment_id(vrfname)
        url = 'bgp/config/vrfs/{}/neighbor'.format(vrf_id)
        if nbr_ip is not None:
            url += "/%s" % nbr_ip
        o=applianceRestDeleteBySp(url, sp)
        self.step.genInfo("{}".format(o))

    def unconfig_bgp_on_sp(self, sp, vrfname=None):
        if vrfname is None:
            vrfname = "Default"
        data = {'enable': False}
        vrf_id = self.get_segment_id(vrfname)
        url='bgp/config/vrfs/{}/system'.format(vrf_id)
        o=appliancePostBySp(url, data, sp)
        self.step.genInfo("{}".format(o))

    def BgpNeighbour(self, appliance=None, ID=0):
        #"sample output: {'Local IP': '<redacted-ip>', 'State': '<redacted-ip>', 'Nbr IP': 'Established', 'ASN': '100', 'Router ID': '<redacted-ip>'}"
        if appliance == None:
            appliance = self.spsessions[0]
        k=["Local IP", "Nbr IP",  "Router ID", "ASN", "State"]
        p='(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)'
        r={}
        o = appliance.execute('show bgp segment {} neighbors'.format(ID))
        o=re.findall(p+'[ ]+'+p+'[ ]+'+p+'[ ]+[0-9]+[ ]+[a-zA-Z ]+',o)
        if o == []:
            return r
        for x in o:
            a=x.split()
            if len(a) > 5:
                a.insert(4,' '.join(a[4:len(a)]))
            r[a[1]]=dict(list(zip(k,a)))
        logging.info("{}".format(r))
        return r

    def ValidateBGPStatus(self, Nbr_IP, appliance=None, vrf_name='Default', exp_state='Established', retry=20, wait=10):
        if appliance == None:
            appliance = self.spsessions[0]
        ID = self.get_segment_id(vrf_name)
        orig_retry = retry
        while(retry > 0):
            o = self.BgpNeighbour(appliance, ID)
            if o == {} or o.get(Nbr_IP) == None or o[Nbr_IP]['State'] != exp_state:
                retry = retry - 1
                time.sleep(wait)
                logging.info("Elapsed time: %s of %s" % ((orig_retry - retry) * wait, retry * wait))
                continue
            self.step.genStep("BGP peering state is as expected with {}".format(Nbr_IP))
            return True
        else:
            self.step.genStep("BGP peering state is not as expected with {}. Expected: {}\nActual o/p: {}".format(Nbr_IP,exp_state,o))
            return False
