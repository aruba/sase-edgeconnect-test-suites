import time

from testsuites.system.common.system_helpers import FlowsHelpers, DhcpHelpers
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
from templates.vxoa.system_vxoa_aws_temp import SystemVxoaAwsTemp
import boto3


class SystemVxoaAwsTgwLanIntegrationTemp(SystemVxoaVRFTemp, SystemVxoaAwsTemp):
    """
    Steps of this template:
    author: mchavda
    """

    # Overload the 'init' method to initialize or change variable
    def init(self):
        self.flow_count = 1
        self.flow_index = 0
        self.ol_id = None

    # Overload the 'after' method for some special cases
    def after(self):
        pass

    # Overload the 'before' method for some special cases
    def before(self):
        pass

    def setUp(self):
        self.vrf_init()

        self.access_key = self.drive_data['access_key'][0]
        self.secret_key = self.drive_data['secret_key'][0]
        self.region_us_west_1 = self.drive_data['region_name'][0]
        self.region_us_east_2 = self.drive_data['region_name'][1]
        self.region_ap_south_1 = self.drive_data['region_name'][2]
        self.region_us_west_2 = self.drive_data['region_name'][3]
        self.region_us_east_1 = self.drive_data['region_name'][4]

        self.apply_vrf_interface1 = self.drive_data["apply_vrf_interface"][0]
        self.apply_vrf_interface2 = self.drive_data["apply_vrf_interface"][1]

        self.aws_vpc_1 = self.drive_data['aws_vpc'][0]
        self.aws_rt_1 = self.drive_data['aws_route_table'][0]

        self.spssession1 = boto3.session.Session(
            aws_access_key_id=self.access_key,
            aws_secret_access_key=self.secret_key,
            region_name=self.region_us_west_1)

        self.spssession2 = boto3.session.Session(
            aws_access_key_id=self.access_key,
            aws_secret_access_key=self.secret_key,
            region_name=self.region_us_east_2)

        self.spssession3 = boto3.session.Session(
            aws_access_key_id=self.access_key,
            aws_secret_access_key=self.secret_key,
            region_name=self.region_ap_south_1)

        self.ec2client1 = self.spssession1.client('ec2')
        self.ec2client2 = self.spssession2.client('ec2')
        self.ec2client_ap_south = self.spssession3.client('ec2')
        self.ec2clients = [self.ec2client1, self.ec2client2, self.ec2client_ap_south]

        self.tb_components = ApMgmGlobals.getTestbed().testbed['components']

        feature_dir = os.path.dirname(sys.modules[self.__class__.__module__].__file__)
        self.cal_pem_key = feature_dir + "/" + self.tb_params[self.drive_data["appliance_key_name"][0]]
        self.ohi_pem_key = feature_dir + "/" + self.tb_params[self.drive_data["appliance_key_name"][1]]
        self.ore_pem_key = feature_dir + "/" + self.tb_params[self.drive_data["appliance_key_name"][2]]
        self.vir_pem_key = feature_dir + "/" + self.tb_params[self.drive_data["appliance_key_name"][3]]
        self.sqa3_cal_pem_key = feature_dir + "/" + self.tb_params[self.drive_data["appliance_key_name"][4]]
        os.chmod(self.cal_pem_key, 0o400)
        os.chmod(self.ohi_pem_key, 0o400)
        os.chmod(self.ore_pem_key, 0o400)
        os.chmod(self.vir_pem_key, 0o400)
        os.chmod(self.sqa3_cal_pem_key, 0o400)
        self.tga = createSpecificTgInfos([i for i in self.tb_components.keys() if "TGA" in i],
                                         ssh_private_key=self.cal_pem_key, params_match_rule='full')
        self.tgb = createSpecificTgInfos([i for i in self.tb_components.keys() if "TGB" in i],
                                         ssh_private_key=self.ohi_pem_key, params_match_rule='full')
        self.tga2 = createSpecificTgInfos([i for i in self.tb_components.keys() if "tga2" in i],
                                          ssh_private_key=self.sqa3_cal_pem_key, params_match_rule='full')
        self.mchavda_tga = createSpecificTgInfos([i for i in self.tb_components.keys() if "TGD" in i],
                                                 ssh_private_key=self.ore_pem_key, params_match_rule='full')
        #self.mchavda_tgb = createSpecificTgInfos([i for i in self.tb_components.keys() if "TGE" in i], ssh_private_key=self.vir_pem_key)
        self.tgs = [self.tga[0], self.tgb[0], self.tga2[0], self.mchavda_tga[0]]
        self.tg1_eth1_ip = self.tb_params['TGA1-eth1']
        self.tg2_eth1_ip = self.tb_params['TGA2-eth1']
        self.tgd1_eth1_ip = self.tb_params['TGD1-eth1']
        self.tge1_eth1_ip = self.tb_params['TGE1-eth1']
        self.gmsrest = GmsRest()
        self.sp_rest = RestURL()
        self.sp1 = [i for i in self.sps if "ECVA" in i['name']][0]
        self.sp2 = [i for i in self.sps if "ECVB" in i['name']][0]
        self.sp3 = [i for i in self.sps if "ECVD" in i['name']][0]
        self.sp4 = [i for i in self.sps if "ECVE" in i['name']][0]

        self.traffic_src1 = self.drive_data['traffic_src'][0]
        self.traffic_src2 = self.drive_data['traffic_src'][1]
        self.traffic_src3 = self.drive_data['traffic_src'][2]
        self.traffic_dst1 = self.drive_data['traffic_dst'][0]
        self.traffic_dst2 = self.drive_data['traffic_dst'][1]
        self.flow_src_ip1 = self.drive_data['flow_src_ip'][0]
        self.flow_src_ip4 = self.drive_data['flow_src_ip'][3]
        self.flow_src_ip5 = self.drive_data['flow_src_ip'][4]
        self.flow_dst_ip1 = self.drive_data['flow_dst_ip'][0]
        self.flow_dst_ip4 = self.drive_data['flow_dst_ip'][3]

        self.flow_detail = self.drive_data['flow_detail']
        self.overlay_internet_policy = self.drive_data['overlay_internet_policy'][0]

        self.sqa3_ecva_wan0 = self.drive_data['ecva_wan_address'][0]
        self.sqa3_ecva_wan3 = self.drive_data['ecva_wan_address'][1]
        self.sqa3_ecva_wan15 = self.drive_data['ecva_wan_address'][2]

        self.sqa3_ecvb_wan0 = self.drive_data['ecvb_wan_address'][0]
        self.sqa3_ecvb_wan3 = self.drive_data['ecvb_wan_address'][1]
        self.sqa3_ecvb_wan15 = self.drive_data['ecvb_wan_address'][2]

        self.sqa3_wan0 = self.drive_data['wan_interfaces'][0]
        self.sqa3_wan3 = self.drive_data['wan_interfaces'][1]
        self.sqa3_wan15 = self.drive_data['wan_interfaces'][2]

        self.sqa3_ecva_wan0_ip = self.drive_data["ecva-wan-ip"][0]
        self.sqa3_ecva_wan3_ip = self.drive_data["ecva-wan-ip"][1]
        self.sqa3_ecva_wan15_ip = self.drive_data["ecva-wan-ip"][2]
        self.sqa3_ecvb_wan0_ip = self.drive_data["ecvb-wan-ip"][0]
        self.sqa3_ecvb_wan3_ip = self.drive_data["ecvb-wan-ip"][1]
        self.sqa3_ecvb_wan15_ip = self.drive_data["ecvb-wan-ip"][2]

        self.wan_interfaces = self.dep_interfaces[:3]

        self.wan_labels = self.gmsrest.getWANLabels()
        self.mode = "ipsec_udp"
        self.port = 12000
        self.cross = False
        self.firewall_mode = False

        self.BIO_DefaultLanTGW = self.drive_data['BIO'][5]
        self.auto_nat = self.drive_data['nat-flag'][0]

        self.label_MPLS1 = self.drive_data['all_wan_labels'][0]
        self.label_MPLS2 = self.drive_data['all_wan_labels'][1]
        self.label_INET1 = self.drive_data['all_wan_labels'][2]
        self.label_INET2 = self.drive_data['all_wan_labels'][3]
        self.label_LTE = self.drive_data['all_wan_labels'][4]
        self.label_INET3 = self.drive_data['all_wan_labels'][5]
        self.label_Voice = self.drive_data['all_lan_labels'][0]
        self.label_Data = self.drive_data['all_lan_labels'][1]

        self.ports = None  # verifyFlowsCount method need self.port to be set in system_vxoa_temp.py

        self.vti_subnet_pool_def = self.drive_data['aws_vti_subnet'][0]
        self.vti_subnet_pool = self.drive_data['aws_vti_subnet'][1]
        self.vti_subnet_pool_new = self.drive_data['aws_vti_subnet'][2]
        self.vti_subnet_mask_def = self.drive_data['aws_vti_mask'][0]
        self.vti_subnet_mask = self.drive_data['aws_vti_mask'][1]

        self.nepk1 = self.gmsrest.getAppliancesNepk(self.sp1['name'])
        self.nepk2 = self.gmsrest.getAppliancesNepk(self.sp2['name'])
        self.nepk3 = self.gmsrest.getAppliancesNepk(self.sp3['name'])
        self.nepk4 = self.gmsrest.getAppliancesNepk(self.sp4['name'])

        self.get_tp_aws_tgw_id_to_name()

        self.tgw_mumbai_name = self.drive_data['tgw_name'][0]
        self.transit_gateway_ohio_sqa_name = self.drive_data['tgw_name'][1]
        self.transit_gateway_california_sqa_name = self.drive_data['tgw_name'][2]
        self.tgw_mumbai_auto = self.drive_data['tgw_name'][3]

        self.tgw_mumbai_service_name = "AWS_{}_Primary_TGNM1".format(self.drive_data['tgw_name'][0])
        self.transit_gw_ohio_sqa_service_name = "AWS_{}_Primary_TGNM1".format(self.drive_data['tgw_name'][1])
        self.transit_gw_california_sqa_service_name = "AWS_{}_Primary_TGNM1".format(self.drive_data['tgw_name'][2])
        self.tgw_mumbai_service_auto = "AWS_{}_Primary_TGNM1".format(self.drive_data['tgw_name'][3])

        self.tgw_mumbai_id = self.drive_data['tgw_id'][0]
        self.transit_gateway_ohio_sqa_id = self.drive_data['tgw_id'][1]
        self.transit_gateway_california_sqa_id = self.drive_data['tgw_id'][2]

        self.global_network_GlobalNW_US_id = self.drive_data['global_network_id'][0]
        self.global_network_GlobalNW_Europe_id = self.drive_data['global_network_id'][1]

        self.core_network_GlobalNW_US_id = self.drive_data['core_network_edge_id'][0]
        self.core_network_GlobalNW_Europe_id = self.drive_data['core_network_edge_id'][1]

        self.tgw_mumbai_auto_asn = self.drive_data['tgw_bgp_asn'][0]
        self.bgp_global_asn_start_range = self.drive_data['tgw_bgp_asn_global'][0]
        self.bgp_global_asn_end_range = self.drive_data['tgw_bgp_asn_global'][1]
        self.bgp_global_asn_start_range_new = self.drive_data['tgw_bgp_asn_global'][2]
        self.bgp_global_asn_end_range_new = self.drive_data['tgw_bgp_asn_global'][3]

        self.tgw_cal_rtb = self.drive_data['tgw_rtb'][0]
        self.tgw_ohio_rtb = self.drive_data['tgw_rtb'][1]
        self.tgw_oreg_rtb = self.drive_data['tgw_rtb'][2]
        self.tgw_virg_rtb = self.drive_data['tgw_rtb'][3]

        self.auto_nat = self.drive_data['nat-flag'][0]

        self.app_routes = self.drive_data['app_routes']
        self.cne_ecva_leaned_routes = self.drive_data['cne_ecva_learned_routes']
        self.cne_ecvb_leaned_routes = self.drive_data['cne_ecvb_learned_routes']
        self.internal_subnets = self.drive_data['internal_subnets']

        self.rdist_route_to_sdwan_fabric_name = self.drive_data['rdist_route_to_sdwan_fabric'][0]
        self.def_prio_65505 = self.drive_data["rdist_route_def_prio"][0]
        self.def_prio_65525 = self.drive_data["rdist_route_def_prio"][1]
        self.def_prio_65535 = self.drive_data["rdist_route_def_prio"][2]
        self.set_action_allow = self.drive_data["set_action"][0]
        self.set_action_deny = self.drive_data["set_action"][1]

        self.default_seg = "Default"
        self.blue_seg = self.all_segments[0]
        self.red_seg = self.all_segments[1]

        self.cne_prod_seg = self.drive_data["cne_segments"][0]
        self.cne_sqa_seg = self.drive_data["cne_segments"][1]

        self.default_zone = "Default"
        self.blue_zone = self.drive_data['user_zones'][0]
        self.red_zone = self.drive_data['user_zones'][1]

        self.resource_rule_name_1 = self.drive_data['aws_resource_rule_name'][0]
        self.resource_rule_name_2 = self.drive_data['aws_resource_rule_name'][1]
        self.resource_rule_name_3 = self.drive_data['aws_resource_rule_name'][2]
        self.resource_rule_name_4 = self.drive_data['aws_resource_rule_name'][3]

        self.init()

    def add_tp_aws_subscription(self, access_key, secret_key):
        self.step.genStep("Configure third party AWS subscription.")
        subscription_data = {
            "awsAccessKeyId": access_key,
            "awsSecretAccessKey": secret_key
        }
        self.step.genInfo(subscription_data)
        return postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_SUBSCRIPTION, subscription_data)

    def verify_tp_aws_subscription(self):
        self.step.genStep("Verify third party AWS subscription")
        flag = False
        for i in range(5):
            res = self.get_tp_aws_connectivity()
            self.step.genInfo(res)
            if res['connectivity']:
                subscription = self.get_tp_aws_subscription()
                self.step.genInfo(subscription)
                if len(subscription['awsSecretAccessKey']) == 119:
                    flag = True
                    break
            time.sleep(10)
        assert_true(flag, "Subscription not happened")

    def get_tp_aws_subscription(self):
        self.step.genStep("Get third party AWS subscription")
        return getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_SUBSCRIPTION)

    def get_tp_aws_connectivity(self):
        self.step.genStep("Get third party AWS connectivity")
        return getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_CONNECTIVITY)

    def get_tp_aws_configurations(self):
        self.step.genStep("Get third party AWS configuration")
        return getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_AWSCONFIGURATIONS)

    def delete_tp_aws_subscription(self):
        self.step.genStep("Delete third party AWS subscription.")
        deleteGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_SUBSCRIPTION)

    def configure_tp_aws_interface_labels(self, interfaces_list=[]):
        self.step.genStep("Configure third party AWS subscription.")
        interfaces_data = {"ids": [interfaces_list, []]}
        self.step.genInfo(interfaces_data)
        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_INTERFACES, interfaces_data)
        time.sleep(15)

    def configure_tp_aws_vti_cidr(self, ip, mask):
        self.step.genStep("Configure third party AWS vti subnet pool.")
        if ip.startswith("169.254"):
            vti_cidr_data = {"ipAddress": "{}".format(ip), "mask": "{}".format(mask)}
            self.step.genInfo(vti_cidr_data)
            return postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_VTI_CIDR, vti_cidr_data)
        else:
            assert_true(False, "Provide ip range start with 169.254.x.x")

    def configure_tp_aws_ZONE(self, zone_id):
        self.step.genStep("Configure third party AWS vti subnet pool.")
        vti_cidr_data = {id: "{}".format(zone_id)}
        self.step.genInfo(vti_cidr_data)
        return postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_VTI_CIDR, vti_cidr_data)

    def configure_tp_aws_tunnel_settings(self, label, int_type="lan", mode="ipsec", segments=["Default"],
                                         tunnel_settings=None):
        self.step.genStep("Configure third party AWS tunnel settings in Network Manager.")
        # segment = 0 if segment == "Default" else self.get_segment_id(segment)
        segment = [0 if seg == "Default" else self.get_segment_id(seg) for seg in segments]
        labels_ids = self.get_label_id(int_type=int_type)
        label_id = labels_ids[label]
        tun_setting_data = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_TUNNEL_SETTING)
        self.step.genInfo("Get tunnel setting data")
        self.step.genInfo(tun_setting_data)
        if not tunnel_settings:
            if mode.lower() == "ipsec":
                tunnel_settings = {
                    "admin": "up",
                    "mode": "ipsec",
                    "autoMaxBandwidthEnabled": True,
                    "ipSecSuiteB": "none",
                    "ikeAuthenticationAlgorithm": "sha1",
                    "ikeEncryptionAlgorithm": "aes256",
                    "ikePrf": "auto",
                    "dhgroup": "14",
                    "ikeLifetime": 0,
                    "dpdDelay": 10,
                    "dpdRetry": 3,
                    "idType": "ufqdn",
                    "idStr": "",
                    "exchangeMode": "aggressive",
                    "ikeVersion": 2,
                    "authenticationAlgorithm": "sha1",
                    "encryptionAlgorithm": "aes256",
                    "ipsecAntiReplayWindow": "1024",
                    "lifebytes": 102400,
                    "lifetime": 60,
                    "pfs": True,
                    "pfsgroup": "14",
                    "edgeConnectSegments": segment
                }
            elif mode == "gre":
                tunnel_settings = {
                    "mode": "gre",
                    "ipSecSuiteB": "none",
                    "autoMaxBandwidthEnabled": True,
                    "authenticationAlgorithm": "sha1",
                    "encryptionAlgorithm": "aes256",
                    "ipsecAntiReplayWindow": "1024",
                    "lifetime": 60,
                    "lifebytes": 102400,
                    "pfs": True,
                    "pfsgroup": "14",
                    "ikeAuthenticationAlgorithm": "sha1",
                    "ikeEncryptionAlgorithm": "aes256",
                    "dhgroup": "14",
                    "ikeLifetime": 0,
                    "dpdDelay": 10,
                    "dpdRetry": 3,
                    "idType": "ufqdn",
                    "idStr": "",
                    "exchangeMode": "aggressive",
                    "ikeVersion": "2",
                    "ikePrf": "auto",
                    "edgeConnectSegments": segment
                }
        self.step.genInfo(tunnel_settings)
        tun_setting_data[label_id] = tunnel_settings
        self.step.genInfo(tun_setting_data)
        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_TUNNEL_SETTING, tun_setting_data)

    def configure_tp_aws_tgw_association(self, nepks, tgws=[], cnes=[]):
        self.step.genStep("Configure third party AWS tgw association")
        data = []
        cne_ids = []
        tgw_ids = []
        for ind, nepk in enumerate(nepks):
            if len(tgws) != 0:
                tgw_ids = tgws[ind]
            elif len(cnes) != 0:
                cne_ids = cnes[ind]
            sp_data = {
                "nePk": nepk,
                "priority": 0,
                "tgwTimestamp": 0,
                "cneTimestamp": 0,
                "tgwId": tgw_ids,
                "coreNetworkEdgeId": cne_ids
            }
            data.append(sp_data)
        self.step.genInfo(data)
        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_TGW_ASSOCIATION, data)

    def remove_tp_aws_tgw_association(self, nepks=[]):
        self.step.genStep("Configure third party AWS tgw association")
        data = []
        for nepk in nepks:
            sp_data = {
                "nePk": nepk,
                "priority": 0,
                "tgwTimestamp": 0,
                "cneTimestamp": 0,
                "tgwId": [],
                "coreNetworkEdgeId": []
            }
            data.append(sp_data)
        self.step.genInfo(data)
        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_TGW_ASSOCIATION, data)

    def get_tp_aws_global_net_to_tgw_association(self):
        self.step.genStep("Associate an Appliance to an AWS Network Manager.")
        return getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_GLOBAL_NET_TGW_ASSOCIATION)

    def get_tp_aws_tgw_id_to_name(self):
        self.step.genStep("Get AWS transit gateway ip and name mapping.")
        self.tgw_id_to_name = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_TGW_ID_TO_NAME)

    def get_tgw_id_by_name(self, names):
        data = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_TGW_ID_TO_NAME)
        ids = []
        for name in names:
            for id, tg_name in data.items():
                if name == tg_name:
                    ids.append(id)
        if len(ids) == len(names):
            return ids
        else:
            self.step.genStep(ids)
            assert_true(False, "Ids not found for all TGW")

    def get_tp_aws_tgw_vti_cidr_subnets(self):
        self.step.genStep("Get AWS transit gateway ip and name mapping.")
        self.tgw_vti_cidr_subnets = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_VTI_CIDR_SUBNETS)

    def verify_vti_cidr_subnets(self, nepk, labelId, segment='Default', tun_count=2):
        self.step.genStep("Verify AWS vti subnet pool for NEPK id: {}, label Id: {}, segment: {}, "
                          "tunn count: {}".format(nepk, labelId, segment, tun_count))
        if segment == "Default":
            segment = 0
        else:
            segment = self.get_segment_id(segment)

        for i in range(30):
            count = 0
            flag = False
            vti_subnets = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_VTI_CIDR_SUBNETS)
            if not vti_subnets and tun_count == 0:
                self.step.genInfo(vti_subnets)
                flag = True
                break
            elif vti_subnets and tun_count == 0:
                for data in vti_subnets:
                    if data['nepk'] == nepk and data['labelID'] == labelId and data['segment'] == segment and data['vtiInterface'].startswith("vti"):
                        self.step.genInfo(data)
                        count += 1
                if count == tun_count:
                    flag = True
                    break
            elif vti_subnets and tun_count >= 2:
                for data in vti_subnets:
                    if data['nepk'] == nepk and data['labelID'] == labelId and data['segment'] == segment and data['vtiInterface'].startswith("vti"):
                        self.step.genInfo(data)
                        count += 1
                if count == tun_count:
                    flag = True
                    break
            time.sleep(20)
        assert_true(flag, "Expected tunnels are not up - actual:{} & expected:{}".format(count, tun_count))

    def add_label(self, lan_label=None, wan_label=None):
        self.step.genInfo("Configure label on GMS")
        self.step.genInfo("update lan labels: {}".format(lan_label))
        self.step.genInfo("update wan labels: {}".format(wan_label))
        data = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS)
        if lan_label:
            data["lan"].update(lan_label)
            self.step.genInfo(data)
            postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, data)
        elif wan_label:
            wan_label_ids = [id for id in data['wan']]
            wan_label_list = [data['wan'][i]["name"] for i in wan_label_ids]
            new_wan_labe_id = [i for i in wan_label]
            if wan_label[new_wan_labe_id[0]]["name"] not in wan_label_list:
                data["wan"].update(wan_label)
                self.step.genInfo("Wan label {} added".format(wan_label[new_wan_labe_id[0]]["name"]))
                self.step.genInfo(data)
                postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, data)
            else:
                self.step.genInfo(data)
                self.step.genInfo("{} Label already present".format(wan_label[new_wan_labe_id[0]]["name"]))

    def configure_tp_aws_tgw_bgp_asn_global_pool(self, start_range=None, end_range=None):
        self.step.genStep("Configure third party AWS tgw BGP ASN global pool")
        self.step.genStep("ASN assignment to appliances start from the given range")
        if not start_range:
            start_range = self.bgp_global_asn_start_range
        if not end_range:
            end_range = self.bgp_global_asn_end_range
        data = {"startRange": start_range, "endRange": end_range}
        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_BGP_ASN, data)

    def get_tp_aws_tgw_bgp_asn_global_pool(self):
        self.step.genStep("Configure third party AWS tgw BGP ASN global pool")
        self.bgp_gloabl_asn_pool = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_BGP_ASN)
        self.step.genInfo("Global ASN pool range - {}".format(self.bgp_gloabl_asn_pool))
        return self.bgp_gloabl_asn_pool

    def get_bgp_state_all_vrfs_neighbor(self, nepk):
        self.step.genStep("Get bgp neighbor state for all vrfs")
        bgp_sessions = getGmsRestSession(GmsRestURL.BGP_STATE_ALL_VRFS_NEIGHBOR % nepk)
        return bgp_sessions

    def verify_bgp_state_all_vrfs_neighbor(self, nepk1):
        pass

    def get_tp_aws_tgw_connection_status(self, nepk):
        self.step.genStep("Get TGWs association connection status")
        tgw_connection_status = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_CONNECTION_STATUS % nepk)
        self.step.genInfo(tgw_connection_status)
        return tgw_connection_status

    def verify_tp_aws_tgw_connection_status(self, nepk, conn=2, segment='Default', conn_status='Up'):
        self.step.genStep("Verify TGWs association tunnels established for nepk: {}, segment: {}, count: {}".format(
            nepk, segment, conn))
        all_tun_up = None
        for i in range(45):         # usually 6 mins takes for tunnels to come up, 9 mins extra added
            all_tunnels = self.get_tp_aws_tgw_connection_status(nepk)
            all_tun_up = [True for con in all_tunnels if con['connectionStatus'] == conn_status and con['segment'] == segment]
            #true_values = [x for x in all_tun_up if x]
            if len(all_tun_up) == conn and all(all_tun_up):
                break
            time.sleep(20)
        assert_true(len(all_tun_up) == conn, "Connection not established")

    def get_all_passthrough_tunnels(self):
        self.step.genStep("Get all passthrough tunnels list")
        passthrough_tunnels = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_PASSTHROUGH_TUNNELS_ALL_APPLIANCES)
        self.step.genInfo(passthrough_tunnels)
        return passthrough_tunnels

    def get_all_tp_peername_passthrough_tunnels(self):
        self.step.genStep("Get all third party passthrough tunnels list")
        passthrough_tunnels = self.get_all_passthrough_tunnels()
        tp_tunnels_list = list()
        for k, v in passthrough_tunnels.items():
            for i, j in v.items():
                if j['tag'].startswith("ThirdParty_AWS"):
                    self.step.genInfo(j['peerName'])
                    tp_tunnels_list.append(j['peerName'])
        peername_list = set(tp_tunnels_list)
        self.step.genInfo(peername_list)
        return peername_list

    def get_all_tp_aws_tgw_zones(self):
        self.step.genStep("Get all third party zones list")
        zones = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_ZONE)
        self.step.genInfo(zones)
        return zones

    def get_all_tp_aws_tgw_segments(self):
        self.step.genStep("Get all third party segments list")
        segments = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_AWS_SEGMENTS)
        self.step.genInfo(segments)
        return segments

    def configure_tp_aws_tgw_segment_zone_association(self, aws_tgw_rtb=[], aws_cne_segment=[], segment="Default",
                                                      zone="Default"):
        self.step.genStep("Configure third party AWS tgw segment and zone")
        segment_id = 0 if segment == "Default" else self.get_segment_id(segment)
        # zone = 0 if zone == "Default" else self.get_zone_id_vrf(segment, zone)
        seg_zone_maps = getGmsRestSession(GmsRestURL.VRF_SEGMENT_ZONES_MAP)
        zone_id = None
        for i in seg_zone_maps:
            if i["vrfName"] == segment and i["zoneName"] == zone:
                zone_id = i["zoneId"]
                break
        all_tgw_segments = self.get_all_tp_aws_tgw_segments()
        # self.step.genInfo(all_tgw_segments)
        aws_tgw_seg_rtb = []
        aws_segment = []
        for rtb_name in aws_tgw_rtb:
            for seg_obj in all_tgw_segments:
                if rtb_name == seg_obj['awsSegmentName']:
                    rtb_name_id = "{}({})".format(rtb_name, seg_obj['awsSegmentId'])
                    # self.step.genInfo(rtb_name_id)
                    aws_tgw_seg_rtb.append(rtb_name_id)
                    # self.step.genInfo(seg_obj)
                    aws_segment.append(seg_obj)
                    break
        aws_seg_ids = []
        for cne_seg in aws_cne_segment:
            for seg_obj in all_tgw_segments:
                if cne_seg == seg_obj['awsSegmentName']:
                    aws_seg_ids.append(seg_obj['awsSegmentId'])
                    aws_segment.append(seg_obj)
                    break
        # self.step.genInfo(aws_tgw_seg_rtb)
        # self.step.genInfo(aws_segment)
        data = [
            {
                "edgeConnectSegment": segment_id,
                "edgeConnectFirewallZone": zone_id,
                "awsCneSegment": aws_seg_ids,
                "awsTgwSegment": aws_tgw_seg_rtb,
                "id": 0,
                "awsSegment": aws_segment
            }
        ]
        self.step.genInfo(data)
        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_ZONE, data)

    def delete_tp_aws_tgw_segment_zone_association(self, segment="Default", zone="Default"):
        self.step.genStep("Delete all third party zones list")
        segment_id = 0 if segment == "Default" else self.get_segment_id(segment)
        seg_zone_maps = getGmsRestSession(GmsRestURL.VRF_SEGMENT_ZONES_MAP)
        zone_id = None
        for i in seg_zone_maps:
            if i["zoneName"] == zone and i["vrfName"] == segment:
                zone_id = i["zoneId"]
                break
        data = [
           {
              "edgeConnectSegment": segment_id,
              "edgeConnectFirewallZone": zone_id,
              "awsCneSegment": [],
              "awsTgwSegment": [],
              "id": 0,
              "awsSegment": []
           }]
        zones = postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_ZONE, data)
        self.step.genInfo(zones)
        return zones

    def get_all_tp_aws_tgw_artifacts(self):
        self.step.genStep("Get all third party artifacts list")
        artifacts = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_AWS_ARTIFACTS)
        self.step.genInfo(artifacts)
        return artifacts

    def get_all_tp_aws_tgw_appliance_artifacts_config(self):
        self.step.genStep("Get all third party appliance artifacts config info")
        app_artifacts = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_AWS_APPLIANCE_ARTIFACT_CONFIG)
        self.step.genInfo(app_artifacts)
        return app_artifacts

    def get_all_tp_aws_region_id_and_name_mapping(self):
        self.step.genStep("Get all third party appliance artifacts config info")
        mapping = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_REGION_ID_AND_NAME_MAPPING)
        self.step.genInfo(mapping)
        return mapping

    def pause_orchestration(self, flag=True):
        self.step.genStep("Pause orchestration: {}".format(flag))
        data = {"paused": flag}
        self.step.genInfo(data)
        res = postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_AWS_PAUSE_ORCHESTRATION, data)
        return res

    def get_gms_job_13(self):
        self.step.genStep("GMS Job 13 - Get the latest AWS TGW and Core Network resources")
        res = getGmsRestSession(GmsRestURL.GMS_JOB_CATEGORY % "13")
        self.step.genInfo(res)
        return res

    def refresh_gms_job_13(self):
        self.step.genStep("GMS Job 13 - Refresh the latest AWS TGW and Core Network resources")
        self.get_gms_job_13()
        data = {
           "jobCategory": "13",
           "config": {

           },
           "schedule": {
              "runNow": True
           },
           "description": "Get AWS Transit Gateways and Global Networks data",
           "targetAppliance": {
              "nePks": [],
              "groupPks": [
                 "0.Network"
              ]
           }
        }
        res = postGmsRestSession(GmsRestURL.GMS_JOB_CATEGORY % "13", data)
        self.step.genInfo(res)
        return res

    def configure_aws_resources(self, rule_name, nepk, sp, region, vpc, route_table):
        self.step.genStep("Configure AWS resources for cloud-deployed EdgeConnect appliances")
        app_artifacts = self.get_all_tp_aws_tgw_appliance_artifacts_config()
        artifacts_index = [i for i, j in enumerate(app_artifacts) if rule_name == j['ruleName']]
        len_of_arti = len(app_artifacts)
        all_artifacts = self.get_all_tp_aws_tgw_artifacts()
        aws_vpc_obj = [i for i in all_artifacts[region] if i['vpcName'] == vpc][0]
        aws_vpc_id = aws_vpc_obj['vpcId']
        for k, v in aws_vpc_obj['routeTableArtifactMap'].items():
            if v['routeTableName'] == route_table:
                aws_rtb_id = v['routeTableId']
        if artifacts_index:
            app_artifacts[artifacts_index[0]]['awsRegion'] = region
            app_artifacts[artifacts_index[0]]['awsRegionStr'] = region
            app_artifacts[artifacts_index[0]]['awsVpcName'] = vpc
            app_artifacts[artifacts_index[0]]['awsVpcId'] = aws_vpc_id
            app_artifacts[artifacts_index[0]]['awsRtbName'] = route_table
            app_artifacts[artifacts_index[0]]['awsRtbId'] = aws_rtb_id
        else:
            data = {
                "id": len_of_arti+1,
                "ruleName": rule_name,
                "appliance": {
                    "region": [],
                    "group": [],
                    "nePk": [
                        "{}".format(nepk)
                    ],
                    "all": False
                },
                "applianceStr": sp['name'],
                "awsRegion": region,
                "awsRegionStr": region,
                "awsVpcName": vpc,
                "awsVpcId": aws_vpc_id,
                "awsRtbName": route_table,
                "awsRtbId": aws_rtb_id
            }
            self.step.genInfo(data)
            app_artifacts.append(data)
        self.step.genInfo(app_artifacts)
        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_AWS_APPLIANCE_ARTIFACT_CONFIG, app_artifacts)

    def delete_aws_resources(self):
        self.step.genStep("Delete AWS resources for cloud-deployed EdgeConnect appliances")
        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_AWS_APPLIANCE_ARTIFACT_CONFIG, [])

    def add_services_name(self, services=[]):
        self.step.genStep("Add services in the available policies in BIO breakout config.")
        ser_dict = dict()
        for ind, ser in enumerate(services):
            name_dict = dict()
            name_dict['name'] = ser
            ser_dict['service_{}'.format(ind)] = name_dict
        postGmsRestSession(GmsRestURL.OVERLAY_SERVICE, ser_dict)
        time.sleep(10)

    def get_services_name(self, services_names=[]):
        self.step.genStep("Get service number for given TGW name list or return full output of services.")
        services_data = getGmsRestSession(GmsRestURL.OVERLAY_SERVICE)
        self.step.genInfo(services_data)
        service_num = []
        if services_names:
            for ser_name in services_names:
                for k, v in services_data.items():
                    if ser_name in v['name']:
                        service_num.append(k)
                        break
            self.step.genInfo(service_num)
            return service_num
        else:
            return services_data

    def check_passthrough_tunnel_state(self, sp=None, tunnel='all', tunnel_type='all', expected_admin_status='up', expected_oper_status='Up - Active', loop=21, interval=20):
        self.step.genStep("Verifying Passthrough tunnel %s status in %s" % (tunnel, sp['name']))
        for i in range(loop):
            try:
                self.check_tunnel_status(sp=sp, tunnel=tunnel, tunnel_type=tunnel_type, expected_admin_status=expected_admin_status, expected_oper_status=expected_oper_status)
                success = True
                break
            except Exception as e:
                success = False
                print(e)
                time.sleep(interval)
                continue
        assert_true(success, "Passthrough tunnel %s is not in expected state %s in %s" %(tunnel, expected_oper_status, sp['name']))
        self.step.genInfo("Passthrough tunnel %s status in %s is in expected state(%s)" % (tunnel, sp['name'], expected_oper_status))

    def verify_bgp_session_established(self, nepk, int_label_id, segment="Default", count=0):
        self.step.genStep("Verify bgp session between app and TGW established for nepk: {}, int_label_id: {}, "
                          "segment: {}, count: {}".format(nepk, int_label_id, segment, count ))
        flag = False
        for i in range(30):
            con_status = self.get_tp_aws_tgw_connection_status(nepk)
            con_status_list = []
            for con in con_status:
                for k, v in con['bgpStatus'].items():
                    if v == 'Established' and con['interface_label'] == int_label_id and con['segment'] == segment:
                        con_status_list.append(v)
            if len(con_status_list) == count:
                flag = True
                break
            else:
                time.sleep(20)
        assert_true(flag, "Connection not established")

    def get_sp_routes(self, sp, segment='Default'):
        self.step.genStep("Verify EBGP third party routes and vti tunnel as nexthop")
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_SUBNETS3_ALL % segment_id, sp)
        self.step.genInfo(rest_data)
        return rest_data

    def verify_sp_route(self, sp, routes, segment='Default', aws_vti_cidr="169.254"):
        self.step.genStep("Verify ebgp routes on appliance")
        for i in range(10):
            found_list = []
            for route in routes:
                flag = False
                routes_data = self.get_sp_routes(sp, segment)
                for ent in routes_data['subnets']['entries']:
                    route_data = ent['state']
                    if route_data['prefix'] == route and route_data['nextHop'].startswith(aws_vti_cidr) and \
                            route_data['peerType'] == 'OTH' and route_data['routeType'] == 'EBGP' and \
                            route_data['ifName'].startswith("vti"):
                        self.step.genInfo("Route found {}, {}, {}, {}, {}".format(route_data['prefix'],
                                                                                  route_data['nextHop'],
                                                                                  route_data['ifName'],
                                                                                  route_data['peerType'],
                                                                                  route_data['routeType']))
                        flag = True
                if not flag:
                    self.step.genInfo("{} route not found".format(route))
                found_list.append(flag)
            if all(found_list):
                assert_true(all(found_list))
                break
            else:
                time.sleep(20)
            self.step.genInfo("{} expected routes not found".format(routes))

    def verify_sp_route_deleted(self, sp, routes, segment='Default'):
        self.step.genStep("Verify ebgp routes on appliance")
        found_list = []
        for route in routes:
            flag = True
            routes_data = self.get_sp_routes(sp, segment)
            for ent in routes_data['subnets']['entries']:
                route_data = ent['state']
                if route_data['prefix'] == route and route_data['nextHop'].startswith("169.254") and \
                        route_data['peerType'] == 'PE' and route_data['routeType'] == 'EBGP' and \
                        route_data['ifName'].startswith("vti"):
                    self.step.genInfo("Route found {}, {}, {}, {}, {}".format(route_data['prefix'],
                                                                              route_data['nextHop'],
                                                                              route_data['ifName'],
                                                                              route_data['peerType'],
                                                                              route_data['routeType']))
                    flag = False
            if flag:
                self.step.genInfo("{} route removed".format(route))
            found_list.append(flag)
        assert_true(all(found_list), "All PE/EBPG routes({}) has not been removed".format(routes))

    def modify_internal_subnets(self, value="ipv4", subnet_to_add=None, subnet_to_remove=None):
        '''
        This method modifies the internal subnet in BIO
        value: "ipv4"/"ipv6"
        subnet_to_add: subnet to be added in internal subnet under value(ipv4/ipv6) list
        subnet_to_remove: subnet to be removed in internal subnet under value(ipv4/ipv6) list
        '''
        self.step.genStep("Modify the internal subnets in BIO config")
        data = getGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2)
        self.step.genInfo(data)
        if subnet_to_add:
            self.step.genStep("Adding new subnet in internal subnets")
            if value in list(data.keys()):
                subnets_list = [x for x in data[value]]
                for subnet in subnet_to_add:
                    if subnet not in subnets_list:
                        subnets_list.append(subnet)
                self.step.genInfo(subnets_list)
                data[value] = subnets_list
        if subnet_to_remove:
            self.step.genStep("Removing subnet in internal subnets")
            if value in list(data.keys()):
                subnets_list = [x for x in data[value]]
                for subnet in subnet_to_remove:
                    if subnet in subnets_list:
                        subnets_list.remove(subnet)
                self.step.genInfo(subnets_list)
                data[value] = subnets_list
        postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2, data)
        self.step.genInfo("Waiting for internal subnets to get applied to appliances")
        time.sleep(60)

    def tunnel_down(self, sp=None, tunnel_name=None):
        """
        This method is used to bring the tunnel down
        :param src:
        :param tunnel_name:
        :return:
        """
        pt_tun_cfg = applianceGet(RestURL.THIRD_PARTY_TUNNELS_CONFIG)
        for tunnel_key, tunnel_dict_value in list(pt_tun_cfg.items()):
            if tunnel_dict_value['alias'] == tunnel_name:
                self.tp_tunnel_data = tunnel_dict_value
                self.tunnel_name = tunnel_key
                break
        if self.tp_tunnel_data:
            self.tp_tunnel_data['admin'] = 'down'
            self.step.genStep("Bring the tunnel down for {}".format(self.tunnel_name))
            tun_data = dict()
            tun_data[self.tunnel_name] = self.tp_tunnel_data
            appliancePostBySp(RestURL.THIRD_PARTY_TUNNELS_CONFIG, tun_data, sp)
            self.step.genInfo("Wait for 30 secs for the tunnel to get down")
            time.sleep(30)
        else:
            self.step.genInfo("Tunnel id not found for {}".format(tunnel_name))

    def tunnel_up(self, sp=None, tunnel_name=None):
        """
        This method is used to bring the tunnel up
        :param src:
        :param tunnel_name:
        :return:
        """
        pt_tun_cfg = applianceGet(RestURL.THIRD_PARTY_TUNNELS_CONFIG)
        for tunnel_key, tunnel_dict_value in list(pt_tun_cfg.items()):
            if tunnel_dict_value['alias'] == tunnel_name:
                self.tp_tunnel_data = tunnel_dict_value
                self.tunnel_name = tunnel_key
                break
        if self.tp_tunnel_data:
            self.tp_tunnel_data['admin'] = 'up'
            self.step.genStep("Bring the tunnel down for {}".format(self.tunnel_name))
            tun_data = dict()
            tun_data[self.tunnel_name] = self.tp_tunnel_data
            appliancePostBySp(RestURL.THIRD_PARTY_TUNNELS_CONFIG, tun_data, sp)
            self.step.genInfo("Wait for 30 secs for the tunnel to get up")
            time.sleep(30)
        else:
            self.step.genInfo("Tunnel id not found for {}".format(tunnel_name))

    def sendTraffic(self, src_ip, dst_ip, traffic_type='icmp', tcp_src_port=80, udp_port=81, duration=100):
        self.step.genStep("Start the {} traffic between TGs".format(traffic_type))
        if traffic_type == 'icmp':
            self.step.genStep("Send ping traffic from tga to tgb.")
            self.tgs[0]['tgsess'].execute('nohup ping %s &' % self.tg2_eth1_ip)
            time.sleep(3)
        if traffic_type == 'tcp':
            self.step.genStep("Send TCP traffic from tga to tgb.")
            self.tgs[1]['tgsess'].execute('nohup sudo iperf -s -p {} &'.format(tcp_src_port))
            self.tgs[0]['tgsess'].execute('nohup sudo iperf -c {} -p {} -t {} &'.format(dst_ip, tcp_src_port, duration))
        if traffic_type == 'udp':
            self.step.genStep("Send UDP traffic from tga to tgb.")
            self.tgs[1]['tgsess'].execute('nohup iperf -s -p {} -u &'.format(udp_port))
            self.tgs[0]['tgsess'].execute('nohup iperf -c {} -p {} -u -t {} &'.format(dst_ip, tcp_src_port, duration))

    # def abortTraffic(self, tgs=None, traffic_type='icmp'):
    #     self.step.genStep("Abort traffic.")
    #     if tgs:
    #         for tg in tgs:
    #             tg['tgsess'].execute("sudo pkill ping")
    #     else:
    #         tgs = self.tgs
    #         if traffic_type == 'icmp':
    #             self.tgs[0]['tgsess'].execute('sudo pkill ping')
    #         else:
    #             self.tgs[0]['tgsess'].execute('sudo pkill iperf')
    #             self.tgs[1]['tgsess'].execute('sudo pkill iperf')

    def configure_default_rtmap_to_subsh(self, sp, rule, prio="65535", set_action="permit"):
        rtmap_outbound = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, sp)
        rtmap_outbound[rule]["prio"][prio]["set"]["action"] = set_action
        self.step.genInfo("Post data: {}".format(rtmap_outbound))
        res = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, rtmap_outbound, sp)
        self.step.genInfo(res)
        time.sleep(5)

    # def startOverlayManager(self):
    #     self.step.genStep("Config Overlay Manager Settings  tunnel to %s" % self.mode)
    #     manager_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
    #     if manager_data['settings'] == None:
    #         manager_data['enable'] = False
    #         manager_data['overwriteExistingTunnels'] = True
    #         manager_data['tunnelMode'] = None
    #         manager_data['settings'] = {}
    #         setting = {
    #             "jitter": 0,
    #             "autoMtu": True,
    #             "dpdDelay": 10,
    #             "udpFlows": 256,
    #             "pfsgroup": "14",
    #             "lifetime": 360,
    #             "ipsecAntiReplayWindow": "1024",
    #             "udpDestinationPort": 4163,
    #             "ikeAuthenticationAlgorithm": "sha1",
    #             "dpdRetry": 5,
    #             "latency": 0,
    #             "selectedFastfail": 1,
    #             "autoMaxBandwidthEnabled": True,
    #             "authenticationAlgorithm": "sha1",
    #             "idStr": "",
    #             "dhgroup": "14",
    #             "fastfailWaitRtt": 5,
    #             "lossVal": 0,
    #             "dscp": "be",
    #             "selectedFec": "disable",
    #             "pfs": True,
    #             "ikeEncryptionAlgorithm": "default",
    #             "fecMinRatio": 0,
    #             "idType": "address",
    #             "lifebytes": 0,
    #             "admin": "up",
    #             "encryptionAlgorithm": "",
    #             "fecMaxRatio": 10,
    #             "mtu": 900,
    #             "exchangeMode": "main",
    #             "mode": "ipsec_udp",
    #             "ikeLifetime": 360,
    #             "retryCount": 30,
    #             "fastfailWaitBase": 150,
    #             "reorderWait": 100
    #         }
    #         for i in range(1, 4):
    #             manager_data['settings'][str(i)] = setting
    #         ret = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, manager_data)
    #     manager_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
    #     manager_data['enable'] = True
    #     manager_data["ipsecUdpGlobalPort"] = 12000
    #     manager_data["overwriteExistingTunnels"] = True
    #     for i in manager_data['settings']:
    #         manager_data['settings'][i]['mode'] = "ipsec_udp"
    #     postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, manager_data)
    #
    # def createBIO(self, BIOdetail=None):
    #     self.step.genStep("Creating overlays")
    #     if BIOdetail is None:
    #         BIOdetail = {'name': "ipsec_udp_test",
    #                    'wanPorts': {"primary": ['1', '2'], "backup": []},
    #                    'boostTraffic': True,
    #                    'zoneId': 0,
    #                    'overlayFallbackOption': '3',
    #                    'internetPolicy': {"policyList": ["backhaul_via_overlay"], "localBreakout": {"primary": [], "backup": []}},
    #                    'match': {"overlayAcl": "{\"data\":{\"Overlay_ipsec_udp_test\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
    #     if self.cross:
    #         BIOdetail['wanPorts']['multiCrossConnect'] = {'Group1': ['1', '2']}
    #     self.gmsrest.removeApplyOverlay()
    #     self.gmsrest.delOverlays()
    #     self.ol_id = self.gmsrest.addOverlay(BIOdetail)
    #     self.step.genInfo("Overlays created")

    def verify_tunnels_up_count(self, sp, expected_tunnels, mode='ipsec_udp', port=None):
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

    def get_third_party_tunnels(self, nepk_id):
        self.step.genInfo("Get Thirdparty tunnels for nepk-id: {}".format(nepk_id))
        all_tunnels = getGmsRestSession(GmsRestURL.GMS_TUNNEL_PT_TUNNELS_IDS % nepk_id)
        all_pt_tunnels = [tun for tun in all_tunnels if 'Passthrough_' in tun]
        return postGmsRestSession(GmsRestURL.GMS_TUNNEL_PT_TUNNELS_CONFIG % nepk_id, all_pt_tunnels)

    def verify_pt_third_party_tunnels(self, nepk_id, pt_tunnel="all", state="up"):
        self.step.genInfo("Get third party tunnels status {} for nepk id: {}".format(state, nepk_id))
        for index in range(30):
            flag = False
            self.step.genInfo("Loop [{}]".format(index))
            cur_timestamp = int(time.time())
            all_tunnels = getGmsRestSession(GmsRestURL.GMS_TUNNEL_PASSTHROUGH_TUNNELS_IDS % (nepk_id, cur_timestamp))
            all_pt_tunnels = [tun for tun in all_tunnels if 'passThrough_' in tun]
            pt_tun_config = postGmsRestSession(GmsRestURL.GMS_TUNNEL_PT_TUNNELS_CONFIG % nepk_id, all_pt_tunnels)
            pt_tun_state = postGmsRestSession(GmsRestURL.GMS_TUNNEL_PT_TUNNELS_STATE % nepk_id, all_pt_tunnels)
            if pt_tunnel == "all":
                return pt_tun_config
            else:
                for ind, val in enumerate(all_pt_tunnels):
                    if pt_tun_config[val]['alias'] == pt_tunnel and state in pt_tun_state[val]['oper'].lower():
                        flag = True
            if flag:
                self.step.genInfo("{} tunnel {}".format(pt_tunnel, state))
                break
            else:
                time.sleep(10)
                continue
        # if tp_tunnel == "all":
        #     return ul_tun_config
        # else:
        #     for ind, val in enumerate(all_ul_tunnels):
        #         if ul_tun_config[val]['alias'] == tp_tunnel:
        #             return val

    def verify_orchestration_stopped(self, nepk):
        self.step.genStep("Verify that tunnels don't come up in 300 sec")
        for i in range(15):
            self.step.genInfo("Loop: {}".format(i))
            con_status = self.get_tp_aws_tgw_connection_status(nepk)
            if con_status == '':
                self.step.genInfo("sleep 20 sec")
                time.sleep(20)
            else:
                assert_true(False, "Pause orchestration didn't work and bgp session came up")

    def enable_nat_flag_under_deployment(self, sp, nat1='', nat2='', nat3=''):
        self.step.genStep("Under deployment page change NAT setting for wan interfaces on appliance")
        old_rest1 = applianceGetBySp(RestURL.DEPLOYMENT, sp)
        self.old_rest1 = copy.deepcopy(old_rest1)
        for intf in old_rest1['modeIfs']:
            if intf['ifName'] == self.wan_interfaces[0]:
                intf['applianceIPs'][0]['behindNAT'] = nat1
            if intf['ifName'] == self.wan_interfaces[1]:
                intf['applianceIPs'][0]['behindNAT'] = nat2
            if intf['ifName'] == self.wan_interfaces[2]:
                intf['applianceIPs'][0]['behindNAT'] = nat3
        appliancePostBySp(RestURL.DEPLOYMENT, old_rest1, sp)

    def addSecurityPolicy_vrf(self, policy=None, src_zone="Default", dst_zone="Default", src_segment="Default", dst_segment="Default", action="allow", acl="", priority='20000', logging="disable", logging_priority="0", rule='enable'):
        self.step.genStep("Adding Security policy rule from vrf %s zone %s to vrf %s zone %s" % (src_segment, src_zone, dst_segment, dst_zone))
        if policy:
            policy_data = policy
        else:
            src_seg_id = 0 if src_segment == "Default" else self.get_segment_id(src_segment)
            dst_seg_id = 0 if dst_segment == "Default" else self.get_segment_id(dst_segment)
            map = str(src_seg_id) + "_" + str(dst_seg_id)
            tail_url = GmsRestURL.VRF_SECURITY_POLICY_MAP % map
            existing_data = getGmsRestSession(tail_url)
            data = {"data": {"map1": {}}, "settings": {"map1": {"logging": {"imp_fw_drop": 2}}}, "options": {"merge": False, "templateApply": False}}
            src_zone_id = self.get_zone_id_vrf(segment_name=src_segment, zone_name=src_zone)
            dst_zone_id = self.get_zone_id_vrf(segment_name=dst_segment, zone_name=dst_zone)
            from_to = str(src_zone_id) + "_" + str(dst_zone_id)
            data1 = {
                from_to: {
                    "prio": {
                        priority: {
                            "match": {'acl': acl},
                            "misc": {'rule': rule, 'logging': logging, 'logging_priority': logging_priority},
                            "comment": "",
                            "gms_marked": True,
                            "set": {'action': action}
                        },
                        "65535": {
                            "match": {},
                            "misc": {'rule': 'enable', 'logging': 'disable', 'logging_priority': 0},
                            "comment": "",
                            "gms_marked": True,
                            "set": {'action': 'deny'}
                        }
                    }
                }
            }
            if existing_data['data'] == None:
                data['data']['map1'] = data1
                policy_data = data
            else:
                # if from_to in existing_data['data']['map1'].keys():
                existing_data['data']['map1'].update(data1)
                policy_data = existing_data
        postGmsRestSession(tail_url, policy_data)
        time.sleep(60)  # waiting for security policy setting to get push to all appliances from orchestrator
        self.step.genInfo("Security policy rule added from vrf %s zone %s to vrf %s zone %s" % (src_segment, src_zone, dst_segment, dst_zone))

    # def configureLabelUnderDeployment(self, sp, label1, label2, label3):
    #     self.step.genStep("Under deployment page change labels for wan interfaces on appliance")
    #     old_rest1 = applianceGetBySp(RestURL.DEPLOYMENT, sp)
    #     self.old_rest1 = copy.deepcopy(old_rest1)
    #     for intf in old_rest1['modeIfs']:
    #         if intf['ifName'] == self.wan_interfaces[0]:
    #             intf['applianceIPs'][0]['label'] = label1
    #         if intf['ifName'] == self.wan_interfaces[1]:
    #             intf['applianceIPs'][0]['label'] = label2
    #         if intf['ifName'] == self.wan_interfaces[2]:
    #             intf['applianceIPs'][0]['label'] = label3
    #     appliancePostBySp(RestURL.DEPLOYMENT, old_rest1, sp)
    #
    # def restoreDeployment(self):
    #     self.step.genStep("Restore Deployment")
    #     for sp in self.sps:
    #         self.enableNATFlagUnderDeployment(sp, nat1=self.auto_nat, nat2=self.auto_nat, nat3=self.auto_nat)
    #         self.configureLabelUnderDeployment(sp, label1=self.label1, label2=self.label2, label3=self.label3)
    #         self.configureFirewallModeUnderDeployment(sp)
    #
    # def configureFirewallModeUnderDeployment(self, sp, f_mode1=0, f_mode2=0, f_mode3=0):
    #     self.step.genStep("Under deployment page change firewall mode for wan interfaces on appliance")
    #     old_rest1 = applianceGetBySp(RestURL.DEPLOYMENT, sp)
    #     for intf in old_rest1['modeIfs']:
    #         if intf['ifName'] == self.wan_interfaces[0]:
    #             intf['applianceIPs'][0]['harden'] = f_mode1
    #         if intf['ifName'] == self.wan_interfaces[1]:
    #             intf['applianceIPs'][0]['harden'] = f_mode2
    #         if intf['ifName'] == self.wan_interfaces[2]:
    #             intf['applianceIPs'][0]['harden'] = f_mode3
    #     appliancePostBySp(RestURL.DEPLOYMENT, old_rest1, sp)
    #
    # def getSpWanPublicIp(self, sp):
    #     self.step.genStep("verify the public ips for wan interfaces on appliance")
    #     sp1_wan_public_ip = {}
    #     if_info = applianceGetBySp(RestURL.NETWORK_INTERFACES, sp)['ifInfo']
    #     for ifc in if_info:
    #         sp1_wan_public_ip[ifc['ifname']] = ifc['publicIp']
    #     return sp1_wan_public_ip
    #
    # def waitForPublicIpDiscovery(self, sp, interface, public_ip):
    #     for i in range(40):
    #         public_ips = self.getSpWanPublicIp(sp)
    #         if public_ips[interface] == public_ip:
    #             wan0_public_ip = public_ips[interface]
    #             break
    #         else:
    #             time.sleep(10)
    #     return wan0_public_ip
    #
    # def sendTraffic(self):
    #     self.step.genStep("Send ping traffic from tga to tgb.")
    #     self.tgs[0]['tgsess'].execute('nohup ping %s &' % self.tg2_eth1_ip)
    #     time.sleep(3)
    #
    # def abortTraffic(self):
    #     self.step.genStep("Abort traffic.")
    #     self.tgs[0]['tgsess'].execute('pkill ping')
    #
    # def restoreIPSecUdpPortOnGMS(self):
    #     self.step.genStep("Restore default IPSec Udp Port to %s on GMS" % self.port)
    #     manager_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
    #     manager_data["ipsecUdpGlobalPort"] = self.port
    #     manager_data["enable"] = True
    #     manager_data["overwriteExistingTunnels"] = True
    #     postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, manager_data)
    #     time.sleep(10)
    #
    # def changeIPSecUdpPortOnGMS(self):
    #     self.step.genStep("Change default IPSec Udp Port to %s on GMS" % self.udp_port)
    #     manager_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
    #     manager_data["ipsecUdpGlobalPort"] = 13000
    #     manager_data["enable"] = True
    #     manager_data["overwriteExistingTunnels"] = True
    #     postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, manager_data)
    #     time.sleep(40)

    def tearDown(self):
        try:
            self.step.genStep("Restore settings as part of Tear down process.")
            # self.abortTraffic()
            # self.restoreDeployment()
            # self.gmsrest.removeApplyOverlay()
            # self.gmsrest.delOverlays()
            # if self.firewall_mode:
            #     self.configureFirewallModeUnderDeployment(self.sps[0])
            #     self.configureFirewallModeUnderDeployment(self.sps[1])
            # self.restoreIPSecUdpPortOnGMS()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
