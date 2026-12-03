import lab_credentials
import copy
import re
import time
import clearpass_helper

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
import session
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp

class SystemVxoaNACAuthTemp(SystemVxoaVRFTemp):
    """

    """
    def setUp(self):
        self.base_init()
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")

        self.appliances = self.drive_data['appliances']
        for sp in self.sps:
            if sp['name'] == self.appliances[0]:
                self.sp1 = sp
            elif sp['name'] == self.appliances[1]:
                self.sp2 = sp
        self.tgs = self.drive_data['tgs']
        self.nac_interfaces = self.drive_data['nac_interfaces']
        self.mac_addresses = self.drive_data['mac_addresses']
        self.invalid_mac_addresses = self.drive_data['invalid_mac_addresses']
        self.BIO = self.drive_data['BIO'][0]
        self.tg_client1 = createSpecificTgInfos([self.tgs[0]], 'full')[0]
        self.tg_client1['datapath_ip'] = self.tb_params['TGAB3-ETH1']
        self.tg_client2 = createSpecificTgInfos([self.tgs[1]], 'full')[0]
        self.tg_client2['datapath_ip'] = self.tb_params['TGAB4-ETH1']
        self.tg_client3 = createSpecificTgInfos([self.tgs[3]], 'full')[0]
        self.tg_client3['datapath_ip'] = self.tb_params['TGA3-ETH1']
        self.tg_server = createSpecificTgInfos([self.tgs[2]], 'full')[0]
        self.remote_dst_ip = self.drive_data['remote_dst_ip'][0]
        self.remote_dst_ip_1 = self.drive_data['remote_dst_ip'][1]
        self.sub_int_1_int = self.drive_data['sub_int_1'][0]
        self.sub_int_1_vlan = self.drive_data['sub_int_1'][1]
        self.sub_int_1_ip = self.drive_data['sub_int_1'][2]
        self.sub_int_1_subint = self.drive_data['sub_int_1'][3]
        self.sub_int_2_int = self.drive_data['sub_int_2'][0]
        self.sub_int_2_vlan = self.drive_data['sub_int_2'][1]
        self.sub_int_2_ip = self.drive_data['sub_int_2'][2]
        self.sub_int_2_subint = self.drive_data['sub_int_2'][3]

        self.tg_vlan_int_1_vlan = self.drive_data['tg_vlan_int_1'][0]
        self.tg_vlan_int_1_int = self.drive_data['tg_vlan_int_1'][1]
        self.tg_vlan_int_1_ip = self.drive_data['tg_vlan_int_1'][2]
        self.tg_vlan_int_1_gw = self.drive_data['tg_vlan_int_1'][3]
        self.tg_vlan_int_1_route = self.drive_data['tg_vlan_int_1'][4]

        self.tg_vlan_int_2_vlan = self.drive_data['tg_vlan_int_2'][0]
        self.tg_vlan_int_2_int = self.drive_data['tg_vlan_int_2'][1]
        self.tg_vlan_int_2_ip = self.drive_data['tg_vlan_int_2'][2]
        self.tg_vlan_int_2_gw = self.drive_data['tg_vlan_int_2'][3]
        self.tg_vlan_int_2_route = self.drive_data['tg_vlan_int_2'][4]

        self.tg_vlan_int_3_vlan = self.drive_data['tg_vlan_int_3'][0]
        self.tg_vlan_int_3_int = self.drive_data['tg_vlan_int_3'][1]
        self.tg_vlan_int_3_ip = self.drive_data['tg_vlan_int_3'][2]
        self.tg_vlan_int_3_gw = self.drive_data['tg_vlan_int_3'][3]
        self.tg_vlan_int_3_route = self.drive_data['tg_vlan_int_3'][4]

        self.clearpass_host = self.drive_data['clearpass_host'][0]
        self.clearpass_base_url = "https://" + self.clearpass_host
        self.clearpass_client_id = self.drive_data['clearpass_client_id'][0]
        self.clearpass_client_secret = self.drive_data['clearpass_client_secret'][0]
        self.clearpass_username = self.drive_data['clearpass_username'][0]
        self.clearpass_password = self.drive_data['clearpass_password'][0]
        self.clearpass_token = ""
        self.clearpass_enforcement_default_profile_file = self.drive_data['clearpass_enforcement_default_profile_file'][0]
        self.clearpass_enforcement_dot1x_profile_file = self.drive_data['clearpass_enforcement_dot1x_profile_file'][0]
        self.clearpass_enforcement_engineering_profile_file = self.drive_data['clearpass_enforcement_engineering_profile_file'][0]
        self.clearpass_enforcement_policy_dot1x_auth_file = self.drive_data['clearpass_enforcement_policy_dot1x_auth_file'][0]
        self.clearpass_enforcement_policy_mac_auth_file = self.drive_data['clearpass_enforcement_policy_mac_auth_file'][0]
        self.clearpass_service_mac_auth_file = self.drive_data['clearpass_service_mac_auth_file'][0]
        self.clearpass_service_dot1x_auth_file = self.drive_data['clearpass_service_dot1x_auth_file'][0]

        self.branch_nat_proto = self.drive_data['branch_nat_proto']
        self.branch_nat_src_subnets = self.drive_data['branch_nat_src_subnets']
        self.branch_nat_dst_subnets = self.drive_data['branch_nat_dst_subnets']
        self.branch_nat_dst_port = self.drive_data['branch_nat_dst_port']
        self.source_local_lan_interface = self.drive_data['source_local_lan_interface']
        self.transit_traffic_lan_interface = self.drive_data['transit_traffic_lan_interface']
        self.transit_traffic_nat_src_subnets = self.drive_data['transit_traffic_nat_src_subnets']
        self.transit_traffic_nat_dst_subnets = self.drive_data['transit_traffic_nat_dst_subnets']
        self.transit_traffic_nat_dst_port = self.drive_data['transit_traffic_nat_dst_port']
        self.dns_servers = self.drive_data['dns_servers']
        self.dns_domains = self.drive_data['dns_domains']
        appliance_short_name = re.sub(r'.*-','', self.sp1['name'])
        self.tg_route_subnet_gws = self.drive_data['tg_route_subnet_gws']

        self.NAC_SCALE_VRF_COUNT = int(self.drive_data['nac_scale_vrf_count'][0])
        self.spirent_dst_subnet = self.drive_data['spirent_dst_subnet'][0]
        self.scale_loopback_ips = self.drive_data['scale_loopback_ips']
        self.scale_loopback_mask = self.drive_data['scale_loopback_mask'][0]


    def enable_nac(self, sp):
        self.step.genInfo("Enabling NAC. Get existing NAC config")
        nac_conf = applianceGetBySp(RestURL.NAC, sp)
        nac_copy = copy.deepcopy(nac_conf)
        nac_copy["nacEnable"] = True
        self.step.genStep("configuring NACEnable to True")
        appliancePostBySp(RestURL.NAC, nac_copy, sp)

    def add_mac_auth_profile(self, sp, name="mac_auth_prof", max_auth_fails=1, reauth=False, reauth_period=86400,
                             reauth_max=3, quiet_period=30, server_retry=3, server_retry_period=60):
        self.step.genInfo("Adding Mac Auth Profile")
        nac_conf = applianceGetBySp(RestURL.NAC, sp)
        nac_copy = copy.deepcopy(nac_conf)
        for prof_id in nac_copy["macAuthProfile"]:
            new_prof_id = int(prof_id) + 1
        nac_copy["macAuthProfile"][new_prof_id] = {"self": new_prof_id, "name": name, "max_auth_fails": max_auth_fails,
                                                   "reauth": reauth, "reauth_period": reauth_period,
                                                   "reauth_max": reauth_max, "quiet_period": quiet_period,
                                                   "server_retry": server_retry,
                                                   "server_retry_period": server_retry_period}
        appliancePostBySp(RestURL.NAC, nac_copy, sp)
        self.step.genStep("Added MacAuth Profile %s" % name)

    def add_dot1x_profile(self, sp, name="dot1x_prof", max_auth_fails=1, max_req=0, eapol_logoff=False,
                          idrequest_period=5, ignore_eapolstart_after_auth=False, quiet_period=30, reauth=False,
                          reauth_max=3, reauth_period=86400, server_retry=3, server_retry_period=60):
        self.step.genInfo("Adding Dot1x Auth Profile")
        nac_conf = applianceGetBySp(RestURL.NAC, sp)
        nac_copy = copy.deepcopy(nac_conf)
        for prof_id in nac_copy["dot1x"]:
            new_prof_id = int(prof_id) + 1
        nac_copy["dot1x"][new_prof_id] = {"self": new_prof_id, "name": name, "max_auth_fails": max_auth_fails,
                                          "max_req": max_req, "eapol_logoff": eapol_logoff,
                                          "idrequest_period": idrequest_period,
                                          "ignore_eapolstart_after_auth": ignore_eapolstart_after_auth,
                                          "quiet_period": quiet_period,"reauth": reauth, "reauth_max": reauth_max,
                                          "reauth_period": reauth_period,"server_retry": server_retry,
                                          "server_retry_period": server_retry_period
                                          }
        appliancePostBySp(RestURL.NAC, nac_copy, sp)
        self.step.genStep("Added Dot1x Auth Profile %s" % name)

    def add_nac_server(self, sp, server_name="", server_ip_addr="", port=1812, secret_key="", interface=""):
        self.step.genStep("Adding NAC server %s" % server_name)
        nac_conf = applianceGetBySp(RestURL.NAC, sp)
        nac_copy = copy.deepcopy(nac_conf)
        # Verified that index is always in serial order even if any server is deleted.

        new_server_index = len(nac_copy["server"]) + 1
        nac_copy["server"][new_server_index] = {"self": new_server_index,
                                   "name": server_name, "address": server_ip_addr, "key": secret_key,
                                   "authport": port, "source_ip_interface": interface}
        self.step.genInfo("NAC data to post %s" % nac_copy)
        appliancePostBySp(RestURL.NAC, nac_copy, sp)
        self.step.genStep("Added nac server %s" % server_name)
    def modify_nac_server(self, sp, server_name="", server_ip_addr="", port=1812, secret_key="", interface=""):
        self.step.genStep("Modifying NAC server %s" % server_name)
        nac_conf = applianceGetBySp(RestURL.NAC, sp)
        nac_copy = copy.deepcopy(nac_conf)
        for ser in nac_copy["server"]:
            if nac_copy["server"][ser]["name"] == server_name:
                nac_copy["server"][ser]["address"] = server_ip_addr
                nac_copy["server"][ser]["key"] = secret_key
                nac_copy["server"][ser]["authport"] = port
                nac_copy["server"][ser]["source_ip_interface"] = interface
                break
        self.step.genInfo("NAC data to post %s" % nac_copy)
        appliancePostBySp(RestURL.NAC, nac_copy, sp)
        self.step.genStep("Modified nac server %s" % server_name)

    def add_nac_server_group(self, sp, name, servers):
        self.step.genStep("Adding NAC servergroup %s" % name)
        nac_conf = applianceGetBySp(RestURL.NAC, sp)
        nac_copy = copy.deepcopy(nac_conf)
        # Verified that index is always in serial order even if any server is deleted.
        new_server_index = len(nac_copy["serverGroup"]) + 1
        nac_copy["serverGroup"][new_server_index] = {"self": new_server_index, "name": name, "server": {}}
        srv_index = 1
        for server in servers:
            nac_copy["serverGroup"][new_server_index]["server"][srv_index] = {"self": srv_index, "name": server}
            srv_index += 1
        appliancePostBySp(RestURL.NAC, nac_copy, sp)
        self.step.genStep("Added nac server group %s" % name)

    def add_aaa_profile(self, sp, name="aaa_prof", da_enable=False, da_server="default", dot1x_profile="default",
                        mac_profile="default",dot1x_default_role="default",mac_default_role="default",
                        dot1x_server_group="default",mac_server_group="default"):
        self.step.genStep("Adding NAC AAA Profile %s" % name)
        nac_conf = applianceGetBySp(RestURL.NAC, sp)
        nac_copy = copy.deepcopy(nac_conf)
        for prof_id in nac_copy["aaaProfile"]:
            new_prof_id = int(prof_id) + 1
        nac_copy["aaaProfile"][new_prof_id] = {"self": new_prof_id, "name": name, "da_enable": da_enable,
                                               "da_server": da_server, "dot1x_profile": dot1x_profile,
                                               "mac_profile": mac_profile, "dot1x_default_role": dot1x_default_role,
                                               "mac_default_role": mac_default_role,
                                               "dot1x_server_group": dot1x_server_group,
                                               "mac_server_group": mac_server_group
                                               }
        appliancePostBySp(RestURL.NAC, nac_copy, sp)

    def modify_aaa_profile(self, sp, name="aaa_prof", da_enable=False, da_server="default", dot1x_profile="default",
                        mac_profile="default", dot1x_default_role="default", mac_default_role="default",
                        dot1x_server_group="default", mac_server_group="default"):
        self.step.genStep("Modifying NAC AAA Profile %s" % name)
        nac_conf = applianceGetBySp(RestURL.NAC, sp)
        nac_copy = copy.deepcopy(nac_conf)
        for prof_id in nac_copy["aaaProfile"]:
            if nac_copy["aaaProfile"][prof_id]["name"] == name:
                nac_copy["aaaProfile"][prof_id]["da_enable"] = da_enable
                nac_copy["aaaProfile"][prof_id]["da_server"] = da_server
                nac_copy["aaaProfile"][prof_id]["dot1x_profile"] = dot1x_profile
                nac_copy["aaaProfile"][prof_id]["mac_profile"] = mac_profile
                nac_copy["aaaProfile"][prof_id]["dot1x_default_role"] = dot1x_default_role
                nac_copy["aaaProfile"][prof_id]["mac_default_role"] = mac_default_role
                nac_copy["aaaProfile"][prof_id]["dot1x_server_group"] = dot1x_server_group
                nac_copy["aaaProfile"][prof_id]["mac_server_group"] = mac_server_group
                break
        appliancePostBySp(RestURL.NAC, nac_copy, sp)
        self.step.genStep("Modified nac AAA Profile %s" % name)

    def apply_nac_policies(self, sp, interface, aaa_profile, auth_type):
        self.step.genStep("Applying NAC Policies for interface %s" % interface)
        nac_conf = applianceGetBySp(RestURL.NAC, sp)
        nac_copy = copy.deepcopy(nac_conf)
        auth_type_id = 0
        if auth_type == "trusted":
            auth_type_id = 0
        elif auth_type == "both":
            auth_type_id = 1
        elif auth_type == "dot1x":
            auth_type_id = 2
        elif auth_type == "mac":
            auth_type_id = 3
        else:
            assert_true(False, "Error: No valid match for auth_type found")

        for intf in nac_copy["applyPolicies"]["if"]:
            if intf == interface:
                nac_copy["applyPolicies"]["if"][intf] = {"self": interface, "auth_type": auth_type_id,
                                                         "profile": aaa_profile
                                                        }
                break
        appliancePostBySp(RestURL.NAC, nac_copy, sp)
        self.step.genStep("Applied nac policies for interface %s" % interface)

    def remove_nac_config(self, sp):
        self.step.genInfo("Disabling NAC. Get existing NAC config")
        nac_conf = applianceGetBySp(RestURL.NAC, sp)
        nac_copy = copy.deepcopy(nac_conf)
        for intf in nac_conf["applyPolicies"]["if"]:
            nac_copy["applyPolicies"]["if"][intf] = {"self": intf, "auth_type": 0, "profile": "none"}
        appliancePostBySp(RestURL.NAC, nac_copy, sp)
        self.step.genStep("Removed NAC Apply Policies conf")
        for aaa_prof in nac_conf["aaaProfile"]:
            if int(aaa_prof) > 1:
                del nac_copy['aaaProfile'][aaa_prof]
        appliancePostBySp(RestURL.NAC, nac_copy, sp)
        self.step.genStep("Removed configured aaaProfiles")
        for sg in nac_conf["serverGroup"]:
            if int(sg) > 1:
                del nac_copy['serverGroup'][sg]
        for ser in nac_conf["server"]:
            if int(ser) > 1:
                del nac_copy['server'][ser]
        appliancePostBySp(RestURL.NAC, nac_copy, sp)
        self.step.genStep("Removed configured serverGroups and Servers")
        for mac_auth in nac_conf["macAuthProfile"]:
            if int(mac_auth) > 1:
                del nac_copy['macAuthProfile'][mac_auth]
        for dot1x in nac_conf["dot1x"]:
            if int(dot1x) > 1:
                del nac_copy['dot1x'][dot1x]
        appliancePostBySp(RestURL.NAC, nac_copy, sp)
        self.step.genStep("Removed configured MacAuthProfiles and Dot1xProfiles")
        #nac_copy["nacEnable"] = False
        #appliancePostBySp(RestURL.NAC, nac_copy, sp)
        #self.step.genStep("configured NACEnable to False")

    def modify_dot1x_auth_profile(self, sp, name, max_auth_fails=None, quiet_period=None,
                             max_req=None, idrequest_period=None, reauth=None, reauth_max=None,
                             reauth_period=None, ignore_eapolstart_after_auth=None, eapol_logoff=None):
        self.step.genInfo("Getting existing NAC config")
        nac_conf = applianceGetBySp(RestURL.NAC, sp)
        nac_dot1x_auth_config = copy.deepcopy(nac_conf)
        index = 0
        for prof_id in nac_dot1x_auth_config['dot1x']:
            if nac_dot1x_auth_config['dot1x'][prof_id]['name'] == name:
                index = prof_id
                break
        else:
            assert_true(False, "Profile index couldn't be found for profile %s" % name)
        if max_auth_fails != None:
            nac_dot1x_auth_config["dot1x"][index]["max_auth_fails"] = max_auth_fails
        if quiet_period != None:
            nac_dot1x_auth_config["dot1x"][index]["quiet_period"] = quiet_period
        if max_req != None:
            nac_dot1x_auth_config["dot1x"][index]["max_req"] = max_req
        if idrequest_period != None:
            nac_dot1x_auth_config["dot1x"][index]["idrequest_period"] = idrequest_period
        if reauth != None:
            nac_dot1x_auth_config["dot1x"][index]["reauth"] = reauth
        if reauth_max != None:
            nac_dot1x_auth_config["dot1x"][index]["reauth_max"] = reauth_max
        if reauth_period != None:
            nac_dot1x_auth_config["dot1x"][index]["reauth_period"] = reauth_period
        if ignore_eapolstart_after_auth != None:
            nac_dot1x_auth_config["dot1x"][index]["ignore_eapolstart_after_auth"] = ignore_eapolstart_after_auth
        if eapol_logoff != None:
            nac_dot1x_auth_config["dot1x"][index]["eapol_logoff"] = eapol_logoff
        appliancePostBySp(RestURL.NAC, nac_dot1x_auth_config, sp)


    def modify_mac_auth_profile(self, sp, name, max_auth_fails=None, reauth=None, reauth_period=None,
                             reauth_max=None, quiet_period=None):
        self.step.genInfo("Getting existing NAC config")
        nac_conf = applianceGetBySp(RestURL.NAC, sp)
        nac_mac_auth_config = copy.deepcopy(nac_conf)
        index = 0
        for prof_id in nac_mac_auth_config['macAuthProfile']:
            if nac_mac_auth_config['macAuthProfile'][prof_id]['name'] == name:
                index = prof_id
                break
        else:
            assert_true(False, "Profile index couldn't be found for profile %s" % name)
        if max_auth_fails != None:
            nac_mac_auth_config["macAuthProfile"][index]["max_auth_fails"] = max_auth_fails
        if quiet_period != None:
            nac_mac_auth_config["macAuthProfile"][index]["quiet_period"] = quiet_period
        if reauth != None:
            nac_mac_auth_config["macAuthProfile"][index]["reauth"] = reauth
        if reauth_period != None:
            nac_mac_auth_config["macAuthProfile"][index]["reauth_period"] = reauth_period
        if reauth_max != None:
            nac_mac_auth_config["macAuthProfile"][index]["reauth_max"] = reauth_max
        self.step.genInfo("NAC data to post %s" % nac_mac_auth_config)
        appliancePostBySp(RestURL.NAC, nac_mac_auth_config, sp)

    def configure_mac_auth(self, sp, mac_auth_prof="mac_auth_prof",
                           server_name="srv1", server_ip_addr="", secret_key="", server_interface="",
                           server_group="srv_grp1", servers=[],
                           aaa_prof="aaa_prof", aaa_mac_profile="", aaa_mac_server_group="",
                           apply_interface="lan0", apply_aaa_prof="", apply_auth_type="mac"
                           ):
        if not server_ip_addr:
            server_ip_addr = (lab_credentials.get('ip_0967'))
        if not secret_key:
            secret_key = "Testing123"
        if not server_interface:
            server_interface = "wan0"
        if not servers:
            servers = [server_name]
        if not aaa_mac_profile:
            aaa_mac_profile = mac_auth_prof
        if not aaa_mac_server_group:
            aaa_mac_server_group = server_group
        if not apply_aaa_prof:
            apply_aaa_prof = aaa_prof
        self.enable_nac(sp)
        self.add_mac_auth_profile(sp, name=mac_auth_prof)
        self.add_nac_server(sp, server_name=server_name, server_ip_addr=server_ip_addr, secret_key=secret_key, interface=server_interface)
        self.add_nac_server_group(sp, server_group, servers)
        self.add_aaa_profile(sp, name=aaa_prof, mac_profile=aaa_mac_profile, mac_server_group=aaa_mac_server_group, dot1x_server_group=aaa_mac_server_group)
        self.apply_nac_policies(sp, apply_interface, apply_aaa_prof, apply_auth_type)


    def modify_dot1x_auth_profile(self, sp, name, eapol_logoff=None, idrequest_period=None,
                                  ignore_eapolstart_after_auth=None, max_req=None, max_auth_fails=None, reauth=None,
                                  reauth_period=None, reauth_max=None, quiet_period=None):
        self.step.genInfo("Getting existing NAC config")
        nac_conf = applianceGetBySp(RestURL.NAC, sp)
        nac_dot1x_auth_config = copy.deepcopy(nac_conf)
        index = 0
        for prof_id in nac_dot1x_auth_config['dot1x']:
            if nac_dot1x_auth_config['dot1x'][prof_id]['name'] == name:
                index = prof_id
                break
        else:
            assert_true(False, "Profile index couldn't be found for profile %s" % name)
        if eapol_logoff != None:
            nac_dot1x_auth_config["dot1x"][index]["eapol_logoff"] = eapol_logoff
        if idrequest_period != None:
            nac_dot1x_auth_config["dot1x"][index]["idrequest_period"] = idrequest_period
        if ignore_eapolstart_after_auth != None:
            nac_dot1x_auth_config["dot1x"][index]["ignore_eapolstart_after_auth"] = ignore_eapolstart_after_auth
        if max_req != None:
            nac_dot1x_auth_config["dot1x"][index]["max_req"] = max_req
        if max_auth_fails != None:
            nac_dot1x_auth_config["dot1x"][index]["max_auth_fails"] = max_auth_fails
        if quiet_period != None:
            nac_dot1x_auth_config["dot1x"][index]["quiet_period"] = quiet_period
        if reauth != None:
            nac_dot1x_auth_config["dot1x"][index]["reauth"] = reauth
        if reauth_period != None:
            nac_dot1x_auth_config["dot1x"][index]["reauth_period"] = reauth_period
        if reauth_max != None:
            nac_dot1x_auth_config["dot1x"][index]["reauth_max"] = reauth_max
        self.step.genInfo("NAC data to post %s" % nac_dot1x_auth_config)
        appliancePostBySp(RestURL.NAC, nac_dot1x_auth_config, sp)


    def configure_dot1x_auth(self, sp, dot1x_prof="dot1x_prof",
                           server_name="srv1", server_ip_addr="", secret_key="", server_interface="",
                           server_group="srv_grp1", servers=[],
                           aaa_prof="aaa_prof", aaa_dot1x_profile="", aaa_dot1x_server_group="",
                           apply_interface="lan0", apply_aaa_prof="", apply_auth_type="dot1x"
                           ):
        if not server_ip_addr:
            server_ip_addr = (lab_credentials.get('ip_0967'))
        if not secret_key:
            secret_key = "Testing123"
        if not server_interface:
            server_interface = "wan0"
        if not servers:
            servers = [server_name]
        if not aaa_dot1x_profile:
            aaa_dot1x_profile = dot1x_prof
        if not aaa_dot1x_server_group:
            aaa_dot1x_server_group = server_group
        if not apply_aaa_prof:
            apply_aaa_prof = aaa_prof
        self.enable_nac(sp)
        self.add_dot1x_profile(sp, name=dot1x_prof)
        self.add_nac_server(sp, server_name=server_name, server_ip_addr=server_ip_addr, secret_key=secret_key, interface=server_interface)
        self.add_nac_server_group(sp, server_group, servers)
        self.add_aaa_profile(sp, name=aaa_prof, dot1x_profile=aaa_dot1x_profile, dot1x_server_group=aaa_dot1x_server_group)
        self.apply_nac_policies(sp, apply_interface, apply_aaa_prof, apply_auth_type)

    def configure_both_auth(self, sp, mac_auth_prof="mac_auth_prof",
                           server_name="srv1", server_ip_addr="", secret_key="", server_interface="",
                           server_group="srv_grp1", servers=[],
                           aaa_prof="aaa_prof", aaa_mac_profile="", aaa_mac_server_group="",
                           apply_interface="lan0", apply_aaa_prof="", apply_auth_type="both",
                            dot1x_prof="dot1x_prof", aaa_dot1x_profile="", aaa_dot1x_server_group=""):
        if not server_ip_addr:
            server_ip_addr = (lab_credentials.get('ip_0967'))
        if not secret_key:
            secret_key = "Testing123"
        if not server_interface:
            server_interface = "wan0"
        if not servers:
            servers = [server_name]
        if not aaa_dot1x_profile:
            aaa_dot1x_profile = dot1x_prof
        if not aaa_dot1x_server_group:
            aaa_dot1x_server_group = server_group
        if not apply_aaa_prof:
            apply_aaa_prof = aaa_prof
        if not aaa_mac_profile:
            aaa_mac_profile = mac_auth_prof
        if not aaa_mac_server_group:
            aaa_mac_server_group = server_group
        self.enable_nac(sp)
        self.add_dot1x_profile(sp, name=dot1x_prof)
        self.add_mac_auth_profile(sp, name=mac_auth_prof)
        self.add_nac_server(sp, server_name=server_name, server_ip_addr=server_ip_addr, secret_key=secret_key,
                            interface=server_interface)
        self.add_nac_server_group(sp, server_group, servers)
        self.add_aaa_profile(sp, name=aaa_prof, dot1x_profile=aaa_dot1x_profile,
                             dot1x_server_group=aaa_dot1x_server_group, mac_profile=aaa_mac_profile, mac_server_group=aaa_mac_server_group)
        self.apply_nac_policies(sp, apply_interface, apply_aaa_prof, apply_auth_type)

    def sendPingTraffic(self, tg_client, dst_ip):
        self.step.genStep("Sending Ping Traffic, src tg: %s, dst ip: %s." % (tg_client['name'], dst_ip))
        tg_client['tgsess'].execute("nohup ping %s &" % dst_ip)

    def abortPingTraffic(self, tg_client):
        self.step.genStep("Aborting Ping traffic on tg: %s" % tg_client['name'])
        tg_client['tgsess'].execute("killall ping")

    def abortTCPdump(self, sp):
        spsess = self.spsession[sp['name']]
        applianceCliToShell(spsess)
        command = "killall tcpdump"
        output = spsess.execute(command)
        applianceShellToCli(spsess)

    def get_nac_status(self, sp):
        self.step.genStep('Fetching nacd status')
        output = applianceGetBySp(RestURL.NACD_STATUS, sp)
        self.step.genInfo(output)
        return output

    def get_nac_station_status(self, sp, mac):
        self.step.genStep('Fetching nacd status for station mac %s' % mac)
        data = {"mac": mac}
        output = appliancePostBySp(RestURL.NACD_STATUS, data, sp)
        return output

    def configureVlanOnTG(self, tg, vlan_id, tg_vlan_int, tg_vlan_ip, sp_vlan_ip, dst_net = ""):
        tg_sess = tg['tgsess']
        self.step.genStep("Configure vlan %s for %s interface on TG" % (vlan_id, tg_vlan_int))
        tg_sess.execute('sudo modprobe 8021q')
        tg_sess.execute('lsmod | grep 8021q')
        tg_sess.execute('sudo vconfig add %s %s' % (tg_vlan_int, vlan_id))
        tg_sess.execute('ifconfig %s.%s %s/24 up' % (tg_vlan_int, vlan_id, tg_vlan_ip))
        if dst_net:
            self.step.genStep("Remove existing route on TG")
            tg_sess.execute('route del -net %s' % (dst_net))
            self.step.genStep("Add new static route on TG")
            tg_sess.execute('route add -net %s gw %s dev %s.%s' % (dst_net, sp_vlan_ip, tg_vlan_int, vlan_id))

    def removeVlanOnTG(self, tg, vlan_id, tg_vlan_int, tg_vlan_ip):
        tg_sess = tg['tgsess']
        self.step.genStep("Remove vlan %s for %s interface on TG" % (vlan_id, tg_vlan_int))
        tg_sess.execute('sudo vconfig rem %s.%s' % (tg_vlan_int, vlan_id))


    def get_seg_zone_id(self,zone_name = "Default", seg_name = "Default"):
        self.step.genStep('Get Zone id which is derived from zone name and segments name')
        seg_zone_maps= getGmsRestSession(GmsRestURL.VRF_SEGMENT_ZONES_MAP)
        for zones in seg_zone_maps:
            if zones['zoneName'] == zone_name and zones['vrfName'] == seg_name:
                zoneId = zones['zoneId']
                break
        return zoneId

    def add_sub_interface(self,spa, iface, ip, vlan=None, mask=None, wanNexthop=None, zone="Default", vrf=0, lanSide=False, update_dep={}):
        '''

        :param spa:
        :param iface: interface name as a string eg. "lan0"
        :param ip:
        :param vlan: string value
        :param mask: integer value
        :param update_dep:{
        zone:
        label:
        fwmode:
        }
        :return:

        Enhancement : Added to pass mask as value in argument
        Enhancement Author: Anil Rao (19th April 2021)
        '''
        self.step.genStep("Add sub interface")
        dep_data = applianceGetBySp(RestURL.DEPLOYMENT, spa)
        for dep_ifaces in dep_data["modeIfs"]:  # dep_data["modeIfs"] is a list of dict, lan0/lan1/wan0
            if iface == dep_ifaces["ifName"]:
                dep_ifaces["applianceIPs"].append(dep_ifaces["applianceIPs"][0].copy())
                logging.info("ip.............%s......%s" % (ip, dep_ifaces["applianceIPs"][-1]["ip"]))
                dep_ifaces["applianceIPs"][-1]["ip"] = ip
                if vlan:
                    dep_ifaces["applianceIPs"][-1]["vlan"] = vlan
                if mask is not None:
                    dep_ifaces["applianceIPs"][-1]["mask"] = mask
                if wanNexthop is not None:
                    dep_ifaces["applianceIPs"][-1]["wanNexthop"] = wanNexthop
                dep_ifaces["applianceIPs"][-1]["zone"] = zone
                if vrf != 0:
                    zone_id = self.get_seg_zone_id(zone_name=zone, seg_name=vrf)
                    vrf = self.get_segment_id(segment=vrf)
                else:
                    zone_id = 0
                    vrf = 0

                dep_ifaces["applianceIPs"][-1]["vrf"] = vrf
                dep_ifaces["applianceIPs"][-1]["zone"] = zone_id
                if lanSide:
                    dep_ifaces["applianceIPs"][-1]["lanSide"] = True
                logging.info("Deployment data to post %s" % dep_data)
                appliancePostBySp(RestURL.DEPLOYMENT, dep_data, spa)
                logging.info("Added sub iface %s with ip %s" % (iface, ip))
                if update_dep:
                    update_dep['phy_interface'] = iface
                    self.update_deployment_profile(spa, sub_int_update=True, sub_interfaces=[update_dep])
                    logging.info("Updated Deployment for sub iface %s with ip %s" % (iface, ip))
                break
        else:
            logging.warning("Unable to find the interface %s" % iface)

    def del_sub_interface(self, spa, iface, ip, vlan=None):
        '''

        :param spa:
        :param iface:
        :param ip:
        :param vlan:
        :return:
        '''
        self.step.genInfo("Delete sub interface")
        if vlan:
            vlan = int(vlan)
        dep_data = applianceGetBySp(RestURL.DEPLOYMENT, spa)
        flag = False
        for dep_ifaces in dep_data["modeIfs"]:  # dep_data["modeIfs"] is a list of dict, lan0/lan1/wan0
            if iface == dep_ifaces["ifName"]:
                for sub_iface in dep_ifaces["applianceIPs"]:
                    if sub_iface['ip'] == ip and sub_iface.get("vlan") == vlan:
                        dep_ifaces["applianceIPs"].pop(dep_ifaces["applianceIPs"].index(sub_iface))
                        logging.info("Going to delete the iface %s subinterface %s ip and vlan %s"
                                     % (iface, ip, str(vlan)))
                        logging.info("Deployment data to post %s" % dep_data)
                        appliancePostBySp(RestURL.DEPLOYMENT, dep_data, spa)
                        flag = True
                        break
                else:
                    logging.warning("Unable to find the sub interface ip :%s and vlan %s" % (ip, str(vlan)))
        return flag

    def count_keyword_in_log_messages(self, sp, keyword, file="/var/log/messages"):
        spsess = self.spsession[sp['name']]
        applianceCliToShell(spsess)
        command = "grep '%s' %s | wc -l" % (keyword, file)
        output = spsess.execute(command)
        applianceShellToCli(spsess)
        return int(output)

    def wpa_dot1x_auth_request(self, tg, conf_fp="/etc/wpa_supplicant/wpa_supplicant.conf", intf="eth1"):
        self.step.genInfo("Sending wpa dot1x auth request from tg " + tg['name'])
        cmd = "nohup wpa_supplicant -d -D wired -c %s -i %s &" % (conf_fp, intf)
        self.step.genInfo(cmd)
        output = tg['tgsess'].execute(cmd)
        return output

    def wpa_dot1x_auth_stop(self, tg):
        self.step.genInfo("Stopping wpa dot1x auth request on tg " + tg['name'])
        cmd = "killall wpa_supplicant"
        self.step.genInfo(cmd)
        output = tg['tgsess'].execute(cmd)

    def get_nac_stations(self, sp, mac_address=""):
        cmd = "show nac stations"
        spsess = self.spsession[sp['name']]
        output = spsess.execute(cmd)
        return output

    def get_nac_station_by_mac(self, sp, mac_address=""):
        cmd = "show nac station %s" % mac_address
        spsess = self.spsession[sp['name']]
        output = spsess.execute(cmd)
        lines = output.splitlines()
        result = dict()
        for line in lines:
            if "show nac station" in line or "Displaying" in line or "---------------------" in line:
                continue
            elif ' : ' in line:
                keyval = line.split(' : ', 1)
                result[keyval[0].strip()] = keyval[1].strip()
        return result

    def get_station_eapstate(self, sp, mac):
        # After NAC phase 2 changes, eap state is no longer part of show nac stations cmd output,
        # and need to be fetched from individual show nac station <mac-address> command.
        return self.get_nac_station_by_mac(sp, mac_address=mac)['EAP']

    def verify_nac_station_state(self, sp, mac, pae_state="AUTHENTICATED", eap_state="SUCCESS2 (AUTHORIZED)", auth_type="MAC", interface="", loop=30, wait=3, verify_tunbug_output=True):
        all_status = dict()
        status = dict()
        self.beyond9700 = compareApplianceVersion(self.allspsessions[0], (lab_credentials.get('ip_0446')))
        # After NAC phase 2 changes,
        # the key name 'status' is used instead of 'paeState' in "show nac stations" command output.
        if self.beyond9700:
            keyword = "status"
        else:
            keyword = "paeState"
        for i in range(loop):
            all_status = self.get_nac_status(sp)
            for id in all_status['nacStatus']:
                status = all_status["nacStatus"][id]
                if status["macAddr"] == mac:
                    if status[keyword] == "AUTHENTICATING" or status[keyword] == "INITIALIZE":
                        break
                    else:
                        act_eap_state = self.get_station_eapstate(sp, mac)
                        assert_true(status[keyword] == pae_state and act_eap_state == eap_state and status["auth_type"] == auth_type,
                                    "State match failed for station with mac address %s:\n"
                                    "Exp status/paeState: %s, Act status/paeState: %s\nExp eapState: %s, Act eapState: %s\n"
                                    "Exp auth_type: %s, Act auth_type: %s" % (mac,
                                                                              pae_state, status[keyword],
                                                                              eap_state, act_eap_state,
                                                                              auth_type, status['auth_type']))
                        if interface:
                            assert_true(status['interface'] == interface,
                                        "Interface mismatch for station with mac address %s: Exp: %s, Act: %s"
                                        % (mac, interface, status['interface']))
                        #if verify_tunbug_output:
                            #self.verify_tunbug_output(sp, mac)
                        return
            else:
                #assert_true(False, "No nac station entry present for mac address %s" % mac)
                self.step.genWarning("Did not find entry for nac station with mac address %s while loop count %s/%s" % (mac, str(i+1), str(loop)))
            time.sleep(wait)
        assert_true(False, "Could not find entry for mac address %s" % mac)

    def verify_self_destined_traffic_unauthenticated(self, src_tg, sp, lan_interface="lan0", wan_interface="wan0", src_ip=None, dst_ip=None):
        """
            Dot1x - From unauthenticated clinet - To appliance lan0, wan0, lo0, sd-wan fabric flow, internet flow local breakout - Working
            Dot1x - To unauthenticated client   - From appliance lan0, sd-wan fabric flow with client arp resolved, sd-wan fabric flow without client arp resolved - Working
            Dot1x - From authenticated clinet - To appliance lan0, wan0, lo0, sd-wan fabric flow, internet flow local breakout - Working
            Dot1x - To authenticated client   - From appliance lan0, sd-wan fabric flow with client arp resolved, sd-wan fabric flow without client arp resolved - Working
        """
        appliance_short_name = re.sub(r'.*-','', sp['name'])
        self.step.genStep("Resetting All flows")
        self.spsession[sp['name']].execute("active-flows reset-all")
        if not src_ip:
            src_ip = src_tg['datapath_ip']
        if not dst_ip:
            appliance_lan_ip = self.tb_params[appliance_short_name + '-' + lan_interface.upper()]
            dst_ip = appliance_lan_ip

        time.sleep(30)
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'WAN routing',
             'value': 'Policy Drop (MAC Not authenticated)'
             }
        ]

        self.sendPingTraffic(src_tg, dst_ip)
        time.sleep(30)
        assert_true(self.verifyFlowDetail(src_ip=src_ip, dst_ip=dst_ip,
                                          sp=sp, port=0, multiple_details=True,
                                          expected_flow_details=expected_flow_details))

        self.abortPingTraffic(src_tg)

    def verify_self_destined_traffic_authenticated(self, src_tg, sp, lan_interface="lan0", wan_interface="wan0", src_ip=None, dst_ip=None):
        """
            Dot1x - From unauthenticated clinet - To appliance lan0, wan0, lo0, sd-wan fabric flow, internet flow local breakout - Working
            Dot1x - To unauthenticated client   - From appliance lan0, sd-wan fabric flow with client arp resolved, sd-wan fabric flow without client arp resolved - Working
            Dot1x - From authenticated clinet - To appliance lan0, wan0, lo0, sd-wan fabric flow, internet flow local breakout - Working
            Dot1x - To authenticated client   - From appliance lan0, sd-wan fabric flow with client arp resolved, sd-wan fabric flow without client arp resolved - Working
        """
        appliance_short_name = re.sub(self.tb_params['PORTAL_ACCOUNT']+"-", '', sp['name'])

        if not src_ip:
            src_ip = src_tg['datapath_ip']
        if not dst_ip:
            appliance_lan_ip = self.tb_params[appliance_short_name + '-' + lan_interface.upper()]
            dst_ip = appliance_lan_ip
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': 'pass-through-unshaped'
             }
        ]

        self.sendPingTraffic(src_tg, dst_ip)
        time.sleep(30)
        assert_true(self.verifyFlowDetail(src_ip=src_ip, dst_ip=dst_ip,
                                          sp=sp, port=0, multiple_details=True,
                                          expected_flow_details=expected_flow_details))

        self.abortPingTraffic(src_tg)



    def verify_self_generated_traffic_unauthenticated(self, sp, dst_tg , lan_interface="lan0", wan_interface="wan0", src_ip=None, dst_ip=None):
        """
        Dot1x - To unauthenticated client   - From appliance lan0, sd-wan fabric flow with client arp resolved, sd-wan fabric flow without client arp resolved - Working
        Dot1x - To authenticated client   - From appliance lan0, sd-wan fabric flow with client arp resolved, sd-wan fabric flow without client arp resolved - Working
        """

        tg_short_name = re.sub(self.tb_params['PORTAL_ACCOUNT']+'-', '', dst_tg['name'])

        appliance_short_name = re.sub(self.tb_params['PORTAL_ACCOUNT'] + "-", '', sp['name'])


        if not dst_ip:
            dst_ip = self.tb_params[tg_short_name + "-ETH1"]
        if not src_ip:
            appliance_lan_ip = self.tb_params[appliance_short_name + '-' + lan_interface.upper()]
            src_ip = appliance_lan_ip

        self.step.genStep("Resetting All flows")
        self.spsession[sp['name']].execute("active-flows reset-all")
        time.sleep(10)
        spsess = self.spsession[sp['name']]
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'WAN routing',
             'value': 'Policy Drop (%s)' % lan_interface
             }
        ]

        cmd = "nohup ping %s -I %s &" % (dst_ip, lan_interface)
        applianceCliToShell(spsess)
        spsess.execute(cmd)
        applianceShellToCli(spsess)
        time.sleep(30)
        assert_true(self.verifyFlowDetail(src_ip=src_ip, dst_ip=dst_ip,
                                          sp=sp, port=0, multiple_details=True,
                                          expected_flow_details=expected_flow_details))
        cmd = "killall ping"
        applianceCliToShell(spsess)
        spsess.execute(cmd)
        applianceShellToCli(spsess)


    def verify_self_generated_traffic_authenticated(self, sp, dst_tg, lan_interface="lan0",
                                                      wan_interface="wan0", src_ip=None, dst_ip=None):
        """
        Dot1x - To unauthenticated client   - From appliance lan0, sd-wan fabric flow with client arp resolved, sd-wan fabric flow without client arp resolved - Working
        Dot1x - To authenticated client   - From appliance lan0, sd-wan fabric flow with client arp resolved, sd-wan fabric flow without client arp resolved - Working
        """

        tg_short_name = re.sub(self.tb_params['PORTAL_ACCOUNT'] + '-', '', dst_tg['name'])
        if not dst_ip:
            dst_ip = self.tb_params[tg_short_name + "-ETH1"]
        appliance_short_name = re.sub(self.tb_params['PORTAL_ACCOUNT'] + "-", '', sp['name'])

        if not src_ip:
            appliance_lan_ip = self.tb_params[appliance_short_name + '-' + lan_interface.upper()]
            src_ip = appliance_lan_ip
        spsess = self.spsession[sp['name']]
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': 'pass-through-unshaped'
             }
        ]

        cmd = "nohup ping %s -I %s &" % (dst_ip, lan_interface)
        applianceCliToShell(spsess)
        spsess.execute(cmd)
        applianceShellToCli(spsess)
        time.sleep(30)
        assert_true(self.verifyFlowDetail(src_ip=src_ip, dst_ip=dst_ip,
                                          sp=sp, port=0, multiple_details=True,
                                          expected_flow_details=expected_flow_details))
        cmd = "killall ping"
        applianceCliToShell(spsess)
        spsess.execute(cmd)
        applianceShellToCli(spsess)



    def add_route_vrf(self, sps=None, prefix=("0.0.0.0/0"), nexthop=("0.0.0.0"), interface="default", metric=50, dir="ANY",
                      vrf="Default"):
        self.step.genStep("Adding route for vrf %s" % vrf)
        if sps is None:
            sps = self.sps
        vrf_id = self.get_segment_id(segment=vrf)
        route_data = {
            "prefix": {
                prefix: {
                    "nhop": {
                        nexthop: {
                            "interface": {
                                interface: {
                                    "comment": "Automation",
                                    "metric": metric,
                                    "dir": dir,
                                    "gms_marked": False
                                }
                            }
                        }
                    }
                }
            }
        }
        tail_url = RestURL.VRF_SUBNETS3_CONFIGURED % str(vrf_id)
        list(map(lambda x: appliancePostBySp(tail_url, route_data, x), sps))
        self.step.genInfo("route added for vrf %s" % vrf)


    def remove_interface_from_nac_config(self, sp, del_intf):
        self.step.genStep("Configuring da server in aaa_prof")
        nac_conf = applianceGetBySp(RestURL.NAC, sp)
        nac_copy = copy.deepcopy(nac_conf)
        for intf in nac_conf['applyPolicies']['if']:
            if intf == del_intf:
                nac_copy['applyPolicies']['if'].pop(intf)
                break
        self.step.genInfo("NAC data to post %s" % nac_copy)
        appliancePostBySp(RestURL.NAC, nac_copy, sp)

    def remove_interfaces_from_nac_config(self, sp, del_intfs):
        self.step.genStep("Configuring da server in aaa_prof")
        nac_conf = applianceGetBySp(RestURL.NAC, sp)
        nac_copy = copy.deepcopy(nac_conf)
        for intf in nac_conf['applyPolicies']['if']:
            if intf in del_intfs:
                nac_copy['applyPolicies']['if'].pop(intf)
        self.step.genInfo("NAC data to post %s" % nac_copy)
        appliancePostBySp(RestURL.NAC, nac_copy, sp)

    def configure_dynamic_authorization(self, sp, da_server="", aaa_prof=""):
        self.step.genStep("Configuring da server in aaa_prof")
        nac_conf = applianceGetBySp(RestURL.NAC, sp)
        nac_copy = copy.deepcopy(nac_conf)
        for prof_id in nac_copy['aaaProfile']:
            if nac_copy['aaaProfile'][prof_id]["name"] == aaa_prof:
                nac_copy['aaaProfile'][prof_id]["da_enable"] = True
                nac_copy['aaaProfile'][prof_id]["da_server"] = da_server
                break
        else:
            assert_true(False, "Error: The NAC aaa profile is not yet configured in appliance")

        self.step.genInfo("NAC data to post %s" % nac_copy)
        appliancePostBySp(RestURL.NAC, nac_copy, sp)


    def trigger_dynamic_authorization(self, mac_addr="", da_enf_profile=""):
        import requests
        url = "https://%s/async_netd/cmdctrl/apply_coaprof_clntlist" % self.clearpass_host
        data = {"id": 1, "name": "apply_coaprof_clntlist_request",
                "content": {"macaddr_list": [mac_addr], "enf_profile_name": da_enf_profile}}
        # data = json.dumps(data).encode('utf-8')
        resp = requests.post(url, json=data, auth=(self.clearpass_username, self.clearpass_password), verify=False)

        # resp.status_code
        # {"content": {"macaddr_list": [
        #     {"status_message": "Radius Ecorg-DA-Profile successful for client 00:0c:29:4c:4a:a8.",
        #      "mac_address": "00:0c:29:4c:4a:a8"}], "enf_profile_name": "Ecorg-DA-Profile"}, "id": 1,
        #  "name": "apply_coaprof_clntlist_response"}

    def clear_nac_stations(self, sp, interface):
        self.spsession[sp['name']].execute("interface %s shutdown" % interface)
        time.sleep(3)
        self.spsession[sp['name']].execute("no interface %s shutdown" % interface)

    def rebootAppliance(self, spssession):
        try:
            spssession.execute('write memory')
            self.step.genInfo(spssession.execute("reboot"))
            time.sleep(2)
        except Exception as e:
            pass
        session.waitForAppliancesToReboot([spssession])
        time.sleep(20)
        # self.step.genStep("Wait 45 seconds to reboot %s" % self.sp_name[sp])
        # time.sleep(45)
        self.step.genStep("Regain appliance session")
        # self.spssession.close()
        self.allspsessions = []
        self.sps = ApMgmGlobals.getallAppliance()
        for sp in self.sps:
            app_sess = ApplianceSession(sp)
            self.allspsessions.append(app_sess)
            self.spsession[sp['name']] = app_sess
        self.spsessions = self.allspsessions
        for sp in self.sps:
            if sp['name'] == self.appliances[0]:
                self.sp1 = sp
            elif sp['name'] == self.appliances[1]:
                self.sp2 = sp
