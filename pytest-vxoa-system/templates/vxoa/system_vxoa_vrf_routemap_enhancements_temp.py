import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from testsuites.system.common.OSPF_VR_lib import *
from testsuites.system.common.OSPF_SP_lib import *
from ipaddress import IPv4Interface
from templates.vxoa.system_vxoa_ospf_vrf_temp import SystemVxoaOspfVrf
import re

class SystemVxoaRoutemapEnhancementsTemp(SystemVxoaOspfVrf):
    """
    This is a template for Routemap enhancements testcases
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
        self.red_segment = self.segments[1]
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
        self.ecva_def_seg_static_prefixes = self.getPrefixlistFromRange(self.drive_data['ecva_def_seg_static_prefix_range'])
        self.ecva_red_seg_static_prefixes = self.getPrefixlistFromRange(self.drive_data['ecva_red_seg_static_prefix_range'])
        self.ecvb_def_seg_static_prefixes = self.getPrefixlistFromRange(self.drive_data['ecvb_def_seg_static_prefix_range'])
        self.ecvb_red_seg_static_prefixes = self.getPrefixlistFromRange(self.drive_data['ecvb_red_seg_static_prefix_range'])
        self.tb_vrs = self.drive_data['vrs']
        self.vr_g1_ips = [self.tb_params[x + '-G1'] for x in self.tb_vrs]
        self.vr_g2_ips = [self.tb_params[x + '-G2'] for x in self.tb_vrs]
        self.vr1_prefixes = self.getPrefixlistFromRange(self.drive_data['vr1_prefix_range'])
        self.vr2_prefixes = self.getPrefixlistFromRange(self.drive_data['vr2_prefix_range'])
        self.vr4_prefixes = self.getPrefixlistFromRange(self.drive_data['vr4_prefix_range'])
        self.vr5_prefixes = self.getPrefixlistFromRange(self.drive_data['vr5_prefix_range'])
        self.vr7_prefixes = self.getPrefixlistFromRange(self.drive_data['vr7_prefix_range'])
        self.vr9_prefixes = self.getPrefixlistFromRange(self.drive_data['vr9_prefix_range'])

        self.tga_eth_ips = [self.tb_params[x] for x in self.drive_data['tga_eth_perfv']]
        self.tgb_eth_ips = [self.tb_params[x] for x in self.drive_data['tgb_eth_perfv']]
        self.default_seg_ospf_out_rtmap = self.drive_data['ospf_out_rtmap'][0]
        self.red_seg_ospf_out_rtmap = self.drive_data['ospf_out_rtmap'][1]
        self.default_seg_subsh_out_rtmap = self.drive_data['subsh_out_rtmap'][0]
        self.red_seg_subsh_out_rtmap = self.drive_data['subsh_out_rtmap'][1]
        self.default_seg_bgp_in_rtmap = self.drive_data['bgp_in_rtmap'][0]
        self.red_seg_bgp_in_rtmap = self.drive_data['bgp_in_rtmap'][1]
        self.default_seg_bgp_out_rtmap = self.drive_data['bgp_out_rtmap'][0]
        self.red_seg_bgp_out_rtmap = self.drive_data['bgp_out_rtmap'][1]
        self.vr_names = None

        self.vrs_and_nh = [(self.tb_vrs[0], self.tga_eth_ips[1]), (self.tb_vrs[1], self.vr_g1_ips[2]), (self.tb_vrs[3], self.tgb_eth_ips[1]), (self.tb_vrs[4], self.vr_g1_ips[5]), (self.tb_vrs[6], self.vr_g1_ips[7]), (self.tb_vrs[8], self.vr_g1_ips[9])]  # using VR1, VR2, VR4, VR5, VR7 and VR9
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

    def getPrefixlistFromRange(self, prefix_range):
        """
        prefix_range: [<redacted-ip>/16, <redacted-ip>/24]
        returns ['<redacted-ip>/16', '<redacted-ip>/17', '<redacted-ip>/18', '<redacted-ip>/19', '<redacted-ip>/20', '<redacted-ip>/21', '<redacted-ip>/22', '<redacted-ip>/23', '<redacted-ip>/24']
        """
        ip, start_subnet = prefix_range[0].split('/')
        end_subnet = prefix_range[1].split('/')[1]
        prefix_list = [ip + '/' + str(prefix) for prefix in range(int(start_subnet), int(end_subnet) + 1)]
        return prefix_list

    def confStaticRtsInVr(self, remove=False):
        for vr_data in self.vrs_and_nh:
            vr_info = createSpecificVRInfo([vr_data[0]])[0]
            vr_sess = vr_info['vr_sess']
            next_hop = vr_data[1]
            res = re.search(r'VR(\d+)', vr_data[0].upper())
            vr_num = res.group(1)
            rts_to_add = self.getPrefixlistFromRange(self.drive_data['vr' + vr_num + '_prefix_range'])
            vr_sess.execute('conf t')
            for rt in rts_to_add:
                intf = IPv4Interface(str(rt))
                ip = str(intf.ip)
                ip_mask = str(intf.netmask)
                vr_sess.execute('no ip route %s %s' % (ip, ip_mask))
                if not remove:
                    self.step.genInfo('Adding static route %s in vr: %s' % (ip, vr_info['name']))
                    vr_sess.execute('ip route %s %s %s' % (ip, ip_mask, next_hop))
            vr_sess.execute('end')
            vr_sess.execute('write memory')

    def getVrBgpRoutes(self, vr_sess, full_details=False, community=False):
        vr_sess.execute("terminal length 512")
        o = vr_sess.execute('sh ip route bgp').split('\n')
        bgp_routes = [v for v in o if re.search('B\s+\d+.\d+.\d+.\d+', v)]
        routes = []
        if full_details:
            details_list = ['prefix', 'admin_distance', 'metric']
            for route in bgp_routes:
                details = route.split()
                prefix = details[1]
                admin_distance, metric = details[2][1:-1].split('/')
                route_details = [prefix, admin_distance, metric]
                if community:
                    community_in_vr = ''
                    details_list.append('community')
                    rt_o = vr_sess.execute('sh ip bgp %s' % prefix)
                    match = re.search(r'Community:(.*)', rt_o)
                    if match:
                        community_in_vr = match.group(1).strip().replace('\r', '')
                    route_details.append(community_in_vr)
                routes.append(dict(list(zip(details_list, route_details))))
        else:
            for route in bgp_routes:
                routes.append(route.split()[1])
        return routes


    def getVrOspfRoutes(self, vr_sess, full_details=False):
        vr_sess.execute("terminal length 0")
        o = vr_sess.execute('sh ip route ospf').split('\n')
        ospf_routes = [v for v in o if re.search('O \w+\s+\d+.\d+.\d+.\d+', v)]
        routes = []
        if full_details:
            details_list = ['code', 'prefix', 'distance', 'metric', 'tag']
            for route in ospf_routes:
                details = route.split()
                prefix = details[2]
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
