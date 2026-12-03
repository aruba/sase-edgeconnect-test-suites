from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.appliancerestsession import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
from api.common.vrcli import *

class SystemVxoaVrfBoostCommonTemp(SystemVxoaVRFTemp, FlowsHelpers):
    """
    This is a template for vrf support for boost testcases.
    author: lab_user
    """
    def init(self):
        pass

    def setUp(self):
        pass

    # Following methods are leveraged from system_vxoa_vrf_static_route_subsh_temp.py
    # There is plan to move these to SystemVxoaVRFTemp
    # After that, these will be remove from here
    def enable_subnet_sharing_per_vrf(self, sps=None, vrf='Default', add_local_lan=True, add_local_wan=True, add_local_asn=False,
                                      add_local_communities=False, local_communities=False, rtmap_to_subsh='default_rtmap_to_subsh',
                                      add_local_metric=0, local_asn_filter=False):
        sp_names = [sp['name'] for sp in sps]
        logging.info(sp_names)
        self.step.genInfo("Enabling subnet sharing for vrf %s on appliance(s) %s" % (vrf, sp_names))
        if sps is None:
            sps = self.sps
        segments = self.get_segments()
        for segment in segments:
            logging.info(segment)
            if segment["name"] == vrf:
                vrf_id = segment["id"]
                break
        subnet_data = {"auto_subnet": {"vrf":
                       {vrf_id:
                        {"add_local_lan": add_local_lan, "add_local_wan": add_local_wan, "rtmap_to_subshare": rtmap_to_subsh,
                         "add_local_metric": add_local_metric}}}}
        list(map(lambda x: appliancePostBySp(RestURL.SYSTEM, subnet_data, x), sps))
        self.step.genInfo("Subnet sharing enabled for vrf %s on appliance(s) %s" %(vrf, sp_names))

    def add_redistribution_map(self, sp, map_name, map_type="subshare-out", prio="10", src_proto="local", match_ospf_tag=None,
                               match_ospf_rtype=None, match_comm_flt=None, match_bgp_community=None, set_metric=None, action="permit",
                               set_bgp_lcl_pref=None, set_bgp_med=None, set_nhop_addr=None, set_bgp_asn_prepend_cnt=None, set_ospf_tag=None,
                               match_prefix=None, set_bgp_community=None, rule_comment=None):
        """
        :param sp: self.sps[0],self.sps[1]...
        :param map_name:
        :param map_type: subshare-out, ospf-out, bgp-inbound, bgp-outbound
        :param prio:
        :param src_proto: local, bgp, ospf
        :param match_ospf_tag:
        :param set_ospf_tag:
        :param match_bgp_community:
        :param set_bgp_community:
        :param set_metric:
        :param match_ospf_rtype:
        :param action:
        :return:
        """

        if map_type == "subshare-out":
            cur_data = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, sp)
        elif map_type == "ospf-out":
            cur_data = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_OSPF_OUT, sp)
        elif map_type == "bgp-outbound":
            cur_data = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, sp)
        elif map_type == "bgp-inbound":
            cur_data = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, sp)
        else:
            self.step.genInfo(" Please check map type!!!")
            assert_true(map_type, "subshare-out")

        self.step.genInfo("Route map before update: %s" % cur_data)

        rule_data = {"enabled": True, "gms_marked": False, "match": {}, "set": {}}
        rule_data["match"]["src_proto"] = src_proto 
        if match_prefix is not None:
            rule_data["match"]["prefix"] = match_prefix
        if match_ospf_tag is not None:
            rule_data["match"]["ospf_tag"] = match_ospf_tag
        if match_ospf_rtype is not None:
            rule_data["match"]["ospf_rtype"] = match_ospf_rtype
        if match_comm_flt is not None:
            rule_data["match"]["comm_flt"] = match_comm_flt
        if match_bgp_community is not None:
            rule_data["match"]["bgp_community"] = match_bgp_community
        if set_metric is not None:
            rule_data["set"]["metric"] = set_metric
        if action is not None:
            rule_data["set"]["action"] = action
        if set_bgp_lcl_pref is not None:
            rule_data["set"]["bgp_cl_pref"] = set_bgp_lcl_pref
        if set_bgp_med is not None:
            rule_data["set"]["bgp_med"] = set_bgp_med
        if set_nhop_addr is not None:
            rule_data["set"]["nhop_addr"] = set_nhop_addr
        if set_bgp_asn_prepend_cnt is not None:
            rule_data["set"]["bgp_asn_prepend_cnt"] = set_bgp_asn_prepend_cnt
        if set_ospf_tag is not None:
            rule_data["set"]["ospf_tag"] = set_ospf_tag
        if rule_comment is not None:
            rule_data["set"]["comment"] = rule_comment

        # cur_data.update(rtmap_data)
        if map_name not in cur_data:
            cur_data[map_name] = {}
            cur_data[map_name]["self"] = map_name
            cur_data[map_name]["map_type"] = map_type
            cur_data[map_name]["prio"] = {}
        cur_data[map_name]['prio'][prio] = rule_data
        self.step.genInfo("Route map after update:%s" % cur_data)

        if map_type == "subshare-out":
            data_after_post = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, cur_data, sp)
        elif map_type == "ospf-out":
            data_after_post = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_OSPF_OUT, cur_data, sp)
        elif map_type == "bgp-outbound":
            self.configBGPrm = True
            data_after_post = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, cur_data, sp)
        elif map_type == "bgp-inbound":
            self.configBGPrm = True
            data_after_post = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, cur_data, sp)
        else:
            self.step.genInfo("Please check map type!!!")
        self.step.genInfo("Route map after post:%s" % data_after_post)

    def remove_redistribution_map(self, sps, rtmap="", mapType=""):
        json_data = applianceGetBySp("redistributionMaps?mapType=%s" % mapType, sps)
        if rtmap in json_data:
            del json_data[rtmap]
        self.step.genInfo(json_data)
        appliancePostBySp("redistributionMaps?mapType=%s" % mapType, json_data, sps)

    def create_static_route(self, sp, vrf="Default", subnet="", nhop="0.0.0.0", interface="default", metric="50",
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

    def delete_static_routes(self, sp, vrf="Default"):
        vrf_id = self.get_segment_id(segment=vrf)
        json_data = {}
        rest_url = RestURL.SUBNETS3_CONFIGURED + "/vrfs/" + str(vrf_id)
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, sp)

    def config_vr(self, vrsess, cmd_list=""):
        list(map(lambda x: vrsess.execute(x), cmd_list))
