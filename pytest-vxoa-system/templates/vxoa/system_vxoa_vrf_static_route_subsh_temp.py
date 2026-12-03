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


class SystemVxoaVRFStaticRouteSubshTemp(SystemVxoaVRFTemp, FlowsHelpers):
    """
    This is a template for vrf support for static routes and subnet sharing testcases.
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
        self.sp1_wan_intfs = self.drive_data['sp1_wan_intfs']
        self.sp1_wan_subnets = []
        for intf in self.sp1_wan_intfs:
            ip, mask = self.get_intf_ip_mask(self.sp1, intf)
            self.sp1_wan_subnets.append(self.derive_nw_from_ip_mask(ip=ip, mask=mask))

        self.default_vrf = "Default"
        self.red_vrf = self.drive_data['all_segments'][0]
        self.blue_vrf = self.drive_data['all_segments'][1]

        self.rtmaps = {}
        self.rtmaps = {self.default_vrf: self.redistmaps[0], self.red_vrf: self.redistmaps[1], self.blue_vrf: self.redistmaps[2]}
        self.rtmap_default = self.rtmaps[self.default_vrf]
        self.rtmap_red = self.rtmaps[self.red_vrf]
        self.rtmap_blue = self.rtmaps[self.blue_vrf]

        self.sp1_intf_to_default_vrf_vr = self.drive_data['sp1_intf_to_default_vrf_vr'][0]
        self.default_vrf_vr_intf_to_sp1 = self.drive_data['default_vrf_vr_intf_to_sp1'][0]
        self.sp1_intf_to_red_vrf_vr = self.drive_data['sp1_intf_to_red_vrf_vr'][0]
        self.red_vrf_vr_intf_to_sp1 = self.drive_data['red_vrf_vr_intf_to_sp1'][0]
        self.sp1_intf_to_blue_vrf_vr = self.drive_data['sp1_intf_to_blue_vrf_vr'][0]
        self.blue_vrf_vr_intf_to_sp1 = self.drive_data['blue_vrf_vr_intf_to_sp1'][0]

        self.sp1_vrf_lan_intfs = {}
        self.sp1_vrf_lan_intfs = {self.default_vrf: self.sp1_intf_to_default_vrf_vr,
                                  self.red_vrf: self.sp1_intf_to_red_vrf_vr,
                                  self.blue_vrf: self.sp1_intf_to_blue_vrf_vr}

        self.sp1_intf_to_default_vrf_vr_ip = self.drive_data['sp1_intf_to_default_vrf_vr_ip'][0]
        self.sp1_intf_to_red_vrf_vr_ip = self.drive_data['sp1_intf_to_red_vrf_vr_ip'][0]
        self.sp1_intf_to_blue_vrf_vr_ip = self.drive_data['sp1_intf_to_blue_vrf_vr_ip'][0]

        self.default_vrf_vr_intf_to_sp1_ip = self.drive_data['default_vrf_vr_intf_to_sp1_ip'][0]
        self.red_vrf_vr_intf_to_sp1_ip = self.drive_data['red_vrf_vr_intf_to_sp1_ip'][0]
        self.blue_vrf_vr_intf_to_sp1_ip = self.drive_data['blue_vrf_vr_intf_to_sp1_ip'][0]

        self.sp1_lo0_ip = self.drive_data['sp1_lo0_ip'][0]
        self.sp1_lo0_mask = self.drive_data['sp1_lo0_ip'][1]
        self.sp1_lo1_ip = self.drive_data['sp1_lo1_ip'][0]
        self.sp1_lo1_mask = self.drive_data['sp1_lo1_ip'][1]
        self.sp1_lo2_ip = self.drive_data['sp1_lo2_ip'][0]
        self.sp1_lo2_mask = self.drive_data['sp1_lo2_ip'][1]

        # Following subnets are used for bgp
        """
        self.sp1_default_vrf_vr_lo1_ip = self.drive_data['sp1_default_vrf_vr_lo1_ip'][0]
        self.sp1_red_vrf_vr_lo1_ip = self.drive_data['sp1_red_vrf_vr_lo1_ip'][0]
        self.sp1_blue_vrf_vr_lo1_ip = self.drive_data['sp1_blue_vrf_vr_lo1_ip'][0]
        self.bgp_route_default = self.sp1_default_vrf_vr_lo1_ip
        self.bgp_route_red = self.sp1_red_vrf_vr_lo1_ip
        self.bgp_route_blue = self.sp1_blue_vrf_vr_lo1_ip
        """

        # Following subnet is used for ospf
        """
        self.sp1_default_vrf_vr_lo2_ip = self.drive_data['sp1_default_vrf_vr_lo2_ip'][0]
        self.ospf_route_default = self.sp1_default_vrf_vr_lo2_ip
        """

        self.sp1['vr_names'] = self.drive_data["sp1_vr_names"]
        self.sp2['vr_names'] = self.drive_data["sp2_vr_names"]
        self.sp1_default_vrf_vr = self.sp1['vr_names'][0]
        self.sp1_red_vrf_vr = self.sp1['vr_names'][1]
        self.sp1_blue_vrf_vr = self.sp1['vr_names'][2]
        self.sp2_default_vrf_vr = self.sp2['vr_names'][0]
        self.sp2_red_vrf_vr = self.sp2['vr_names'][1]
        self.sp2_blue_vrf_vr = self.sp2['vr_names'][2]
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

        """
        # Moved to setup case
        for i in range(len(self.vrs)):
            self.disable_vr_paging(self.vrs[i]["vr_sess"])
            for j in range(5):
                self.config_loopback_on_vr(self.vrs[i]['vr_sess'], lback_name="lo%s" %j, lback_ip=self.vr_lbk_ips[j][i])
       
        self.config_loopback_on_vr(self.vrs[0]['vr_sess'], lback_name="lo1", lback_ip=self.sp1_default_vrf_vr_lo1_ip)
        self.config_loopback_on_vr(self.vrs[1]['vr_sess'], lback_name="lo1", lback_ip=self.sp1_red_vrf_vr_lo1_ip)
        self.config_loopback_on_vr(self.vrs[2]['vr_sess'], lback_name="lo1", lback_ip=self.sp1_blue_vrf_vr_lo1_ip)
        self.config_loopback_on_vr(self.vrs[0]['vr_sess'], lback_name="lo2", lback_ip=self.sp1_default_vrf_vr_lo2_ip)
        """

        self.static_route_prefix = self.drive_data['static_route_prefix'][0]
        self.mask_32bit = ("255.255.255.255")
        self.prefixlength_32bit = "32"

        self.exp_tunnel_count = int(self.drive_data['exp_tunnel_count'][0])
        self.beyond9600 = compareApplianceVersion(self.spsessions[1], (lab_credentials.get('ip_0444')))
        self.init()  # Testcase specific init will override this

        self.step.genInfo("Completed Initial setup")

    def enable_subnet_sharing_per_vrf(self, sps=None, vrf='Default', add_local_lan=True, add_local_wan=True, add_local_asn=False,
                                      add_local_communities=False, local_communities=False, rtmap_to_subsh='default_rtmap_to_subsh',
                                      add_local_metric=50, local_asn_filter=False):
        sp_names = [sp['name'] for sp in sps]
        self.step.genInfo("Enabling subnet sharing for vrf %s on appliance(s) %s" % (vrf, sp_names))
        if sps is None:
            sps = self.sps
        segments = self.get_segments()
        for segment in segments:
            logging.info(segment)
            if segment["name"] == vrf:
                vrf_id = segment["id"]
                break
        for sp in sps:
            data = applianceGetBySp(RestURL.SYSTEM, sp)
            """
            data["auto_subnet"]["add_local_lan"] = add_local_lan
            data["auto_subnet"]["add_local_wan"] = add_local_wan
            data["auto_subnet"]["vrf"] = {vrf_id:
                        {"add_local_lan": add_local_lan, "add_local_wan": add_local_wan, "rtmap_to_subshare": rtmap_to_subsh,
                         "add_local_metric": add_local_metric}}
            """
            data["auto_subnet"]["vrf"][str(vrf_id)]["add_local_lan"] = add_local_lan
            data["auto_subnet"]["vrf"][str(vrf_id)]["add_local_wan"] = add_local_wan
            data["auto_subnet"]["vrf"][str(vrf_id)]["rtmap_to_subshare"] = rtmap_to_subsh
            data["auto_subnet"]["vrf"][str(vrf_id)]["add_local_metric"] = add_local_metric
            appliancePostBySp(RestURL.SYSTEM, data, sp)
            self.step.genInfo("Subnet sharing enabled for vrf %s on appliance %s" %(vrf, sp))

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

    def verify_subnet(self, sp, subnet, vrf="Default", metric=None, community=None):
        vrf_id = self.get_segment_id(segment=vrf)
        rest_url = RestURL.SUBNETS3_ALL + "/vrfs/" + str(vrf_id)
        subnet_rest = applianceGetBySp(rest_url, sp)
        self.step.genInfo("Subnet info returned for %s on %s" % (vrf, sp['name']))
        self.step.genInfo(subnet_rest)
        subnet_list = [subnet_rest['subnets']['entries'][i]['state']['prefix'] for i in range(len(subnet_rest['subnets']['entries']))]
        self.step.genInfo("subnet_list is %s" % subnet_list)
        subnet_found = 0
        try:
            index = subnet_list.index(subnet)
            subnet_found = 1
            if metric != None:
                if subnet_rest['subnets']['entries'][index]['state']['metric'] != metric:
                    subnet_found = 0
            if community != None:
                if community not in subnet_rest['subnets']['entries'][index]['state']['community']:
                    subnet_found = 0
        except ValueError:
            subnet_found = 0
        return subnet_found

    def verify_subnet_on_vr(self, vrsession, subnet, iterations=30, interval=10, table="routing"):
        if table == "routing":
            cmd = "show ip route"
        elif table == "bgp":
            cmd = "show ip bgp"
        elif table == "ospf":
            cmd = "show ip ospf rib"
        for i in range(iterations):
            logging.info("Iteration: %s/%s, Interval: %s" % (i+1, iterations, interval))
            output = vrsession.execute(cmd)
            if subnet in output:
                return 1
            else:
                time.sleep(interval)
                continue
        return 0

    def remove_redistribution_map(self, sps, rtmap="", map_type="subshare-out"):
        json_data = applianceGetBySp("redistributionMaps?mapType=%s" % map_type, sps)
        if rtmap.startswith("default_rtmap_to_subsh"):
            json_data[rtmap] = {
                "self": rtmap,
                "map_type": map_type,
                "prio": {
                    "65505": {
                        "self": 65505,
                        "comment": "",
                        "enabled": True,
                        "gms_marked": False,
                        "match": {
                            "src_proto": "local"
                        },
                        "set": {
                            "action": "permit"
                        }
                    },
                    "65525": {
                        "self": 65525,
                        "comment": "",
                        "enabled": True,
                        "gms_marked": False,
                        "match": {
                            "src_proto": "ospf"
                        },
                        "set": {
                            "action": "deny"
                        }
                    },
                    "65535": {
                        "self": 65535,
                        "comment": "",
                        "enabled": True,
                        "gms_marked": False,
                        "match": {
                            "src_proto": "bgp"
                        },
                        "set": {
                            "action": "deny"
                        }
                    }
                }
            }
        elif rtmap.startswith("default_rtmap_bgp_inbound_"):
            # same default settings for both default_rtmap_bgp_inbound_br and default_rtmap_bgp_inbound_pe
            json_data[rtmap] = {
                "self": rtmap,
                "map_type": map_type,
                "prio": {
                    "65535": {
                        "self": 65535,
                        "comment": "",
                        "enabled": True,
                        "gms_marked": False,
                        "match": {
                            "src_proto": "bgp"
                        },
                        "set": {
                            "action": "permit",
                            "bgp_lcl_pref": "100"
                        }
                    }
                }
            }
        elif rtmap.startswith("default_rtmap_bgp_outbound_br"):
            json_data[rtmap] = {
                "self": rtmap,
                "map_type": map_type,
                "prio": {
                    "65485": {
                        "self": 65485,
                        "comment": "",
                        "enabled": True,
                        "gms_marked": False,
                        "match": {
                            "src_proto": "ss-ospf"
                        },
                        "set": {
                            "action": "permit"
                        }
                    },
                    "65495": {
                        "self": 65495,
                        "comment": "",
                        "enabled": True,
                        "gms_marked": False,
                        "match": {
                            "src_proto": "ss-bgp"
                        },
                        "set": {
                            "action": "permit"
                        }
                    },
                    "65505": {
                        "self": 65505,
                        "comment": "",
                        "enabled": True,
                        "gms_marked": False,
                        "match": {
                            "src_proto": "local"
                        },
                        "set": {
                            "action": "permit"
                        }
                    },
                    "65515": {
                        "self": 65515,
                        "comment": "",
                        "enabled": True,
                        "gms_marked": False,
                        "match": {
                            "src_proto": "subshare"
                        },
                        "set": {
                            "action": "permit"
                        }
                    },
                    "65525": {
                        "self": 65525,
                        "comment": "",
                        "enabled": True,
                        "gms_marked": False,
                        "match": {
                            "src_proto": "ospf"
                        },
                        "set": {
                            "action": "permit"
                        }
                    },
                    "65535": {
                        "self": 65535,
                        "comment": "",
                        "enabled": True,
                        "gms_marked": False,
                        "match": {
                            "src_proto": "bgp"
                        },
                        "set": {
                            "action": "permit"
                        }
                    }
                }
            }
        elif rtmap.startswith("default_rtmap_bgp_outbound_pe"):
            json_data[rtmap] = {
                "self": rtmap,
                "map_type": map_type,
                "prio": {
                    "65485": {
                        "self": 65485,
                        "comment": "",
                        "enabled": True,
                        "gms_marked": False,
                        "match": {
                            "src_proto": "ss-ospf"
                        },
                        "set": {
                            "action": "deny"
                        }
                    },
                    "65495": {
                        "self": 65495,
                        "comment": "",
                        "enabled": True,
                        "gms_marked": False,
                        "match": {
                            "src_proto": "ss-bgp"
                        },
                        "set": {
                            "action": "deny"
                        }
                    },
                    "65505": {
                        "self": 65505,
                        "comment": "",
                        "enabled": True,
                        "gms_marked": False,
                        "match": {
                            "src_proto": "local"
                        },
                        "set": {
                            "action": "permit"
                        }
                    },
                    "65515": {
                        "self": 65515,
                        "comment": "",
                        "enabled": True,
                        "gms_marked": False,
                        "match": {
                            "src_proto": "subshare"
                        },
                        "set": {
                            "action": "deny"
                        }
                    },
                    "65525": {
                        "self": 65525,
                        "comment": "",
                        "enabled": True,
                        "gms_marked": False,
                        "match": {
                            "src_proto": "ospf"
                        },
                        "set": {
                            "action": "permit"
                        }
                    },
                    "65535": {
                        "self": 65535,
                        "comment": "",
                        "enabled": True,
                        "gms_marked": False,
                        "match": {
                            "src_proto": "bgp"
                        },
                        "set": {
                            "action": "permit"
                        }
                    }
                }
            }
        elif rtmap.startswith("default_rtmap_to_ospf"):
            json_data[rtmap] = {
                "self": rtmap,
                "map_type": map_type,
                "prio": {
                    "65505": {
                        "self": 65505,
                        "comment": "",
                        "enabled": True,
                        "gms_marked": False,
                        "match": {
                            "src_proto": "local"
                        },
                        "set": {
                            "action": "deny"
                        }
                    },
                    "65515": {
                        "self": 65515,
                        "comment": "",
                        "enabled": True,
                        "gms_marked": False,
                        "match": {
                            "src_proto": "subshare"
                        },
                        "set": {
                            "action": "permit"
                        }
                    },
                    "65535": {
                        "self": 65535,
                        "comment": "",
                        "enabled": True,
                        "gms_marked": False,
                        "match": {
                            "src_proto": "bgp"
                        },
                        "set": {
                            "action": "deny"
                        }
                    }
                }
            }
        else:
            if rtmap in json_data:
                del json_data[rtmap]
        self.step.genInfo(json_data)
        appliancePostBySp("redistributionMaps?mapType=%s" % map_type, json_data, sps)

    def delete_static_routes(self, sp, vrf="Default"):
        vrf_id = self.get_segment_id(segment=vrf)
        json_data = {}
        rest_url = RestURL.SUBNETS3_CONFIGURED + "/vrfs/" + str(vrf_id)
        appliancePostBySp(rest_url, json_data, sp)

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
                 "self": (lab_credentials.get('ip_3042')),
                 "type": "Branch"}
        else:
            x = {'enable': 'true', 'rtmap_inbound': 'default_rtmap_bgp_inbound_br', 'import_rtes': 'true',
                 'export_map': 4294967295, 'next_hop_self': 'false', 'password': '', 'gms_marked': 'false', 'ka': 30,
                 'hold': 90, 'in_med': 0, 'lcl_interface': 'any', 'self': (lab_credentials.get('ip_1714')),
                 'rtmap_outbound': 'default_rtmap_bgp_outbound_br', 'remote_as': 100, 'type': 'Branch'}
        # x={'enable': True, 'rtmap_inbound': 'default_rtmap_bgp_inbound_br', 'import_rtes': True, 'export_map': 4294967295,
        #    'next_hop_self': False, 'password': '', 'gms_marked': False, 'ka': 30, 'hold': 90, 'in_med': 0, 'lcl_interface': 'any',
        #    'self': '<redacted-ip>', 'rtmap_outbound': 'default_rtmap_bgp_outbound_br', 'remote_as': 100, 'type': 'Branch'}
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

    def config_vr(self, vrsess, cmd_list=""):
        logging.info(cmd_list)
        list(map(lambda x: vrsess.execute(x), cmd_list))

    def disable_vr_paging(self, vrsess):
        logging.info("terminal length 0")
        vrsess.execute("terminal length 0")

    def config_loopback_on_vr(self, vrsession, lback_name="lo0", lback_ip=""):
        loopback_cli = ["conf t", "interface %s" % lback_name, "no shut", ("ip address %s 255.255.255.255") % lback_ip, "end", "write"]
        for x in loopback_cli:
            vrsession.execute(x)
            logging.info(x)

    def wildcard_conversion(self, subnet_mask):
        wildcard = []
        for x in subnet_mask.split('.'):
            component = 255 - int(x)
            wildcard.append(str(component))
        wildcard = '.'.join(wildcard)
        return wildcard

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
                            hello_interval=10, dead_interval=40, md5_key=0, admin_status=True):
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
        self.step.genStep('Configure OSPF interface "%s" on the %s segment on the appliance %s.' % (
        interface, segment, sp['name']))
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_CONFIG_INTF % segment_id, sp)
        rest_data[interface] = data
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
            nbr_state_info = [x for x in rest_data['neighborState'] if x['ip_addr'] in neighbors]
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

    def unconfig_ospf_vr(self, vrsession):
        output = vrsession.execute("show running-config | sec ospf")
        remove_ospf_cmd = ""
        if "router ospf" in output:
            lines = output.splitlines()
            for line in lines:
                if "router ospf" in line:
                    remove_ospf_cmd = "no %s" % line
                    break
        if remove_ospf_cmd != "":
            vrsession.execute("configure terminal")
            vrsession.execute(remove_ospf_cmd)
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

    def config_bgp_on_vr(self, vrsession, rtr_id="", neighbor="", asn=100, remote_asn=100, networks=None,
                         redist_connected=False, redist_static=False, redist_ospf=False, from_interface="lo0",
                         send_comm=False, comm_type="both", rtmap=False, rtmap_dir="out"):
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

    def set_label(self, data={}):
        if data == {}:
            data={"wan":{"1":{"name":"MPLS","active":'true',"topology":0}, "2":{"name":"Internet","active":'true',"topology":0},
                         "3":{"name":"LTE","active":'true',"topology":0}, "6":{"name":"MPLS1","active":'true',"topology":0},
                         "7":{"name":"INET1","active":'true',"topology":0}, "8":{"name":"MPLS2","active":'true',"topology":0},
                         "9":{"name":"INET2","active":'true',"topology":0}},
                  "lan":{"4":{"name":"Voice","active":'true',"topology":0}, "5":{"name":"Data","active":'true',"topology":0}}}
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, data)
        self.step.genInfo("Waiting for 90 seconds for labels to get pushed to appliances")
        time.sleep(90)

    def get_label_ids(self, labels=None):
        '''
        This method is used to get the label ids for label names
        :param labels: list of label names
        '''
        int_labels = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS)
        lan_labels = int_labels["lan"]
        wan_labels = int_labels["wan"]
        label_ids = []
        for label in labels:
            for label_id, label_info in list(lan_labels.items()):
                if label == label_info['name']:
                    label_ids.append(label_id)
                    break
            for label_id, label_info in list(wan_labels.items()):
                if label == label_info['name']:
                    label_ids.append(label_id)
                    break
        return label_ids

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

    def ValidateBGPStatus(self, Nbr_IP, appliance=None, vrf_name='Default', exp_state='Established',retry=10,wait=5):
        if appliance == None:
            appliance=self.spsessions[0]
        ID=self.get_segment_id(vrf_name)
        while(retry>0):
            o=self.BgpNeighbour(appliance, ID)
            if o == {} or o.get(Nbr_IP) == None or o[Nbr_IP]['State'] != exp_state:
                retry = retry - 1
                time.sleep(wait)
                continue
            self.step.genStep("BGP peering state is as expected with {}".format(Nbr_IP))
            return True
        else:
            self.step.genStep("BGP peering state is not as expected with {}. Expected: {}\nActual o/p: {}".format(Nbr_IP,exp_state,o))
            return False

    def bounce_vr_intf(self, vrsession, intf="gig1", shutdown=True):
        if shutdown:
            self.step.genStep("shutting down the interface on VR")
            cmd = """conf t
interface """ + intf + """
shutdown
do write memory 
end """
        else:
            self.step.genStep("UN-Shut the interface on VR")
            cmd = """conf t
interface """ + intf + """
no shutdown
do write memory 
end """
        for line in cmd.splitlines():
            output = vrsession.execute(line)

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.abortTraffic()
            self.resetFlows()
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
