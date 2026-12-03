import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_IDS import SystemIDSTemp
import random

import copy
import pandas as pd
import subprocess
import smtplib
import re
from pymongo import MongoClient
import os
from dotenv import set_key, load_dotenv
from jira import JIRA
from tabulate import tabulate
import sys
import pytest


class SystemVxoaIDSIPSTemp(SystemIDSTemp):
    """
    This is a template for IDS/IPS testcases.
    author: Prashant Undodi, Daneswari Devarapu
    """

    def init(self):
        pass

    def setUp(self):
        self.vrf_init()
        all_sps = ApMgmGlobals.getallAppliance()
        self.ids_sps_name = self.drive_data['IDS_appliances']
        self.sps = []
        for sp_name in self.ids_sps_name:
            for sp in all_sps:
                if sp['name'] == sp_name:
                    self.sps.append(sp)
                    break
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        #self.sp3 = self.sps[2]
        self.traffic_src1 = self.drive_data['traffic_src'][0]
        self.traffic_src2 = self.drive_data['traffic_src'][1]
        self.traffic_src3 = self.drive_data['traffic_src'][2]
        self.traffic_dst1 = self.drive_data['traffic_dst'][0]
        self.traffic_dst2 = self.drive_data['traffic_dst'][1]
        self.flow_src_ip1 = self.drive_data['flow_src_ip'][0]
        self.flow_src_ip2 = self.drive_data['flow_src_ip'][1]
        self.flow_src_ip3 = self.drive_data['flow_src_ip'][2]
        self.flow_dst_ip1 = self.drive_data['flow_dst_ip'][0]
        self.flow_dst_ip2 = self.drive_data['flow_dst_ip'][1]
        self.flow_dst_ip3 = self.drive_data['flow_dst_ip'][2]
        self.sp1_intf_to_tg = self.drive_data['sp1_intf_to_tg'][0]
        self.sp2_intf_to_tg = self.drive_data['sp2_intf_to_tg'][0]
        self.url1 = "https://" + self.flow_dst_ip2
        self.HA_apps = self.drive_data['HA_appliances']
        self.ports = self.drive_data['ports']
        self.tgs_name = [self.traffic_src1, self.traffic_src2]
        self.ids_tap_int = self.drive_data['IDS_tap_int']
        self.ids_zone = self.drive_data['IDS_zone']
        self.ids_vrf = self.drive_data['IDS_vrf']
        self.patterns = self.drive_data['patterns']
        self.BIO = self.drive_data['BIO'][0]
        self.exp_tunnel_count = int(self.drive_data['exp_tunnel_count'][0])
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.dst_sess1 = createSpecificTgInfos([self.traffic_dst1], "full")[0]['tgsess']
        self.all_src_sess = []
        self.all_dst_sess = []
        self.src_sess1 = self.tgs[0]['tgsess']
        self.all_src_sess.append(self.src_sess1)
        self.src_sess2 = self.tgs[1]['tgsess']
        self.all_src_sess.append(self.src_sess2)
        self.src_ip=None
        self.dst_ip=None
        self.wanem_session = session.Wan_Emulator(ApMgmGlobals.getTestbed().WEs()[0])
        self.init()  # Testcase specific init will override this
        self.flow_index = -1   # Always interested in the last flow
        self.gms_signature_family_from = "9.3.1"
        self.gms_ips_inline_from = "9.4.1"
        self.vxoa_signature_family_from = (lab_credentials.get('ip_0423'))
        self.vxoa_ecos_info_from = (lab_credentials.get('ip_0430'))
        self.gms_beyond_signature_family = compareVersion(getGmsRestSession(GmsRestURL.GMSSERVER_BRIEFINFO)['release'], self.gms_signature_family_from)
        self.step.genInfo("Completed Initial setup")

    def assign_adv_sec_license(self, sps=None, license_type="adv_sec_standard"):
        self.step.genStep("Assign Advanced Security license %s to appliance(s)" % license_type)
        status = getGmsRestSession(GmsRestURL.LICENSE_PORTAL_APPLIANCE)
        logging.info("license status: %s" % status)
        if not sps:
            sps = self.ids_sps_name
        """
        Commenting out below code because development says CLI to assign/revoke is for internal 
        purpose and they are hidden CLIs and claim support for them. In fact, license revoking
        is not working properly.
        if license_type == "adv_sec_standard":
            feat = "adv_sec_standard"
            display_name = "\"EC-AS\""
        elif license_type == "adv_sec_unlimited":
            feat = "adv_sec_unlimited"
            display_name = "\"EC-UL\""
        for sp in sps:
            self.step.genInfo("Applying advanced security license %s to appliance %s" % (license_type, sp))
            spsession = self.spsession[sp]
            spsession.execute('system eclicense feature %s display-name %s' % (feat, display_name))
            spsession.execute("system eclicense feature %s req-value 1" % feat)
            spsession.execute("write memory")
            self.step.genInfo("Advanced security license applied to appliance %s" % sp)
        """
        if license_type == "adv_sec_standard":
            display_name = "EC-AS"
        elif license_type == "adv_sec_unlimited":
            display_name = "EC-UL"
        for sp in sps:
            self.step.genInfo("Assigning advanced security license %s to appliance %s" % (license_type, sp))
            app_nepk = str(self.getApplianceID(sp))
            base = [status[i]["licenses"]["fx"]["base"]["enable"] for i in range(len(status)) if status[i]['applianceId'] == app_nepk][0]
            mini = [status[i]["licenses"]["fx"]["mini"]["enable"] for i in range(len(status)) if status[i]['applianceId'] == app_nepk][0]
            plus = [status[i]["licenses"]["fx"]["plus"]["enable"] for i in range(len(status)) if status[i]['applianceId'] == app_nepk][0]
            tier_bw = [status[i]["licenses"]["fx"]["tier"]["bandwidth"] for i in range(len(status)) if status[i]['applianceId'] == app_nepk][0]
            tier_display = [status[i]["licenses"]["fx"]["tier"]["display"] for i in range(len(status)) if status[i]['applianceId'] == app_nepk][0]
            boost_bw = [status[i]["licenses"]["fx"]["boost"]["bandwidth"] for i in range(len(status)) if status[i]['applianceId'] == app_nepk][0]
            boost_en = [status[i]["licenses"]["fx"]["boost"]["enable"] for i in range(len(status)) if status[i]['applianceId'] == app_nepk][0]
            post_data = {
                          "license": {
                            "boost": {
                              "bandwidth": boost_bw,
                              "enable": boost_en
                            },
                            "feature": {
                              license_type: {
                                "display": display_name,
                                "reqValue": 1
                              }
                            },
                            "base": {
                              "enable": base
                            },
                            "mini": {
                              "enable": mini
                            },
                            "plus": {
                              "enable": plus
                            },
                            "tier": {
                              "bandwidth": tier_bw,
                              "display": tier_display
                            }
                          }
                        }
            logger.info("Data that will be posted: %s" % post_data)
            postGmsRestSession(GmsRestURL.LICENSE_PORTAL_EC_NEPK % app_nepk, post_data)

    def revoke_adv_sec_license(self, license_type="adv_sec_standard", sps=None):
        """
        self.step.genStep("Revoke Advanced Security license from appliance(s)")
        status = getGmsRestSession(GmsRestURL.LICENSE_PORTAL_APPLIANCE)
        logging.info("license status: %s" % status)
        if not sps:
            sps = self.ids_sps_name
        for sp in sps:
            self.step.genStep("Revoking advanced security license from appliance %s" % sp)
            spsession = self.spsession[sp]
            spsession.execute("system eclicense feature adv_sec_standard req-value 0")
            spsession.execute("system eclicense feature adv_sec_unlimited req-value 0")
        status = getGmsRestSession(GmsRestURL.LICENSE_PORTAL_APPLIANCE)
        logging.info("license status: %s" % status)
        """
        self.step.genStep("Revoke Advanced Security license %s from appliance(s)" % license_type)
        if not sps:
            sps = self.ids_sps_name
        status = getGmsRestSession(GmsRestURL.LICENSE_PORTAL_APPLIANCE)
        for sp in sps:
            self.step.genInfo("Revoking advanced security license %s from appliance %s" % (license_type, sp))
            app_nepk = str(self.getApplianceID(sp))
            base = [status[i]["licenses"]["fx"]["base"]["enable"] for i in range(len(status)) if status[i]['applianceId'] == app_nepk][0]
            mini = [status[i]["licenses"]["fx"]["mini"]["enable"] for i in range(len(status)) if status[i]['applianceId'] == app_nepk][0]
            plus = [status[i]["licenses"]["fx"]["plus"]["enable"] for i in range(len(status)) if status[i]['applianceId'] == app_nepk][0]
            tier_bw = [status[i]["licenses"]["fx"]["tier"]["bandwidth"] for i in range(len(status)) if status[i]['applianceId'] == app_nepk][0]
            tier_display = [status[i]["licenses"]["fx"]["tier"]["display"] for i in range(len(status)) if status[i]['applianceId'] == app_nepk][0]
            boost_bw = [status[i]["licenses"]["fx"]["boost"]["bandwidth"] for i in range(len(status)) if status[i]['applianceId'] == app_nepk][0]
            boost_en = [status[i]["licenses"]["fx"]["boost"]["enable"] for i in range(len(status)) if status[i]['applianceId'] == app_nepk][0]
            post_data = {
                          "license": {
                            "boost": {
                              "bandwidth": boost_bw,
                              "enable": boost_en
                            },
                            "feature": {
                              license_type: {
                                "display": "",
                                "reqValue": 0
                              }
                            },
                            "base": {
                              "enable": base
                            },
                            "mini": {
                              "enable": mini
                            },
                            "plus": {
                              "enable": plus
                            },
                            "tier": {
                              "bandwidth": tier_bw,
                              "display": tier_display
                            }
                          }
                        }
            logger.info("Data that will be posted: %s" % post_data)
            postGmsRestSession(GmsRestURL.LICENSE_PORTAL_EC_NEPK % app_nepk, post_data)

    def check_ids_ips_eligibility(self, sps=None, eligible=True):
        """
        Checks IDS/IPS eligibility of given appliance.
        """
        if not sps:
            sps = self.ids_sps_name
        self.step.genStep("Verify Appliance IDS/IPS Eligibility")
        ids_config = getGmsRestSession(GmsRestURL.IDS_CONFIG)
        logger.info("IDS/IPS config: %s" % ids_config)
        for sp in sps:
            appliance_id = str(self.getApplianceID(sp))
            logger.info("********** Signature Version on %s: %s **********" % (sp, ids_config['configData']['idsVersions'][appliance_id]))
            if appliance_id in ids_config['configData']['supportedAppliances'] and eligible:
                logger.info("Appliance %s is IDS/IPS eligible as expected" % sp)
            elif appliance_id not in ids_config['configData']['supportedAppliances'] and not eligible:
                logger.info("Appliance %s is NOT IDS/IPS eligible as expected" % sp)
            else:
                assert_true(False, "Appliance %s IDS/IPS eligibility is not as expected")

    def check_suricata_engine_version(self, sps=None):
        self.step.genStep("Check suricata engine version used on appliances")
        if not sps:
            sps = self.ids_sps_name
        cmd = "suricata -V"
        suricata_versions = {}
        for sp in sps:
            spsession = self.spsession[sp]
            applianceCliToShell(spsession)
            suricata_ver = spsession.execute(cmd)
            applianceShellToCli(spsession)
            logger.info("\n********** Suricata Engine Version on %s: %s **********" % (sp, suricata_ver))
            suricata_versions[sp] = suricata_ver
        return suricata_versions

    def apply_ids_ips(self, sps=None, mode="ids"):
        self.step.genStep("Apply IDS/IPS on Appliance(s) to Mode %s" % mode)
        if not sps:
            sps = self.ids_sps_name
        ids_state = getGmsRestSession(GmsRestURL.IDS_STATE)
        logger.info("IDS/IPS state before update: %s" % ids_state)
        app_id_list = []
        for sp in sps:
            appliance_id = str(self.getApplianceID(sp))
            app_id_list.append(appliance_id)
        if not ids_state:
            ids_state = {'ids': [], 'disabled': [], 'ips_lookaside': []}
            # Very first time, ids_state can be empty
            self.gms_beyond_ips_inline = compareVersion(
                getGmsRestSession(GmsRestURL.GMSSERVER_BRIEFINFO)['release'], self.gms_ips_inline_from)
            if self.gms_ips_inline_from:
                ids_state['ips_inline'] = []
        available_modes = ids_state.keys()
        for appliance_id in app_id_list:
            for configure_mode in available_modes:
                if appliance_id in ids_state[configure_mode]:
                    ids_state[configure_mode].remove(appliance_id)
            ids_state[mode].append(appliance_id)

        """
        for appliance_id in app_id_list:
            if mode == 'ids':
                if appliance_id in ids_state['disabled']:
                    ids_state['disabled'].remove(appliance_id)
                if appliance_id in ids_state['ips_lookaside']:
                    ids_state['ips_lookaside'].remove(appliance_id)
                if appliance_id in ids_state['ips_inline']:
                    ids_state['ips_inline'].remove(appliance_id)
                if appliance_id not in ids_state['ids']:
                    ids_state['ids'].append(appliance_id)
            elif mode == 'ips_lookaside':
                if appliance_id in ids_state['disabled']:
                    ids_state['disabled'].remove(appliance_id)
                if appliance_id in ids_state['ids']:
                    ids_state['ids'].remove(appliance_id)
                if appliance_id in ids_state['ips_inline']:
                    ids_state['ips_inline'].remove(appliance_id)
                if appliance_id not in ids_state['ips_lookaside']:
                    ids_state['ips_lookaside'].append(appliance_id)
            elif mode == 'ips_inline':
                if appliance_id in ids_state['disabled']:
                    ids_state['disabled'].remove(appliance_id)
                if appliance_id in ids_state['ids']:
                    ids_state['ids'].remove(appliance_id)
                if appliance_id in ids_state['ips_lookaside']:
                    ids_state['ips_lookaside'].remove(appliance_id)
                if appliance_id not in ids_state['ips_inline']:
                    ids_state['ips_inline'].append(appliance_id)
            elif mode == 'disabled':
                if appliance_id in ids_state['ids']:
                    ids_state['ids'].remove(appliance_id)
                if appliance_id in ids_state['ips_lookaside']:
                    ids_state['ips_lookaside'].remove(appliance_id)
                if appliance_id in ids_state['ips_inline']:
                    ids_state['ips_inline'].remove(appliance_id)
                if appliance_id not in ids_state['disabled']:
                    ids_state['disabled'].append(appliance_id)
        """
        #ids_state['nePks'] = ids_state['ids'] + ids_state['ips_lookaside'] + ids_state['ips_inline'] + ids_state['disabled']
        ids_state['nePks'] = [j for i in available_modes for j in ids_state[i]]
        logging.info("ids_state data that will be posted: %s" % ids_state)
        putGmsRestSession(GmsRestURL.IDS_STATE, ids_state)
        self.step.genInfo("Waiting for 120 seconds for IDS/IPS settings to get pushed to all appliances")
        time.sleep(120)

    def verify_ids_ips_state(self, sps=None, mode="ids"):
        """
        It will check if given list of sps are in given IDS/IPS state (mode)
        """
        self.step.genStep("Verify IDS/IPS State on Appliance(s)")
        if not sps:
            sps = self.ids_sps_name
        ids_state = getGmsRestSession(GmsRestURL.IDS_STATE)
        logger.info("IDS/IPS state: %s" % ids_state)
        if not ids_state and mode == "disabled":
            logger.info("Appliances are in disabled mode as expected")
            return
        for sp in sps:
            appliance_id = str(self.getApplianceID(sp))
            logging.info("Appliance: %s; App ID/nePk: %s" % (sp, appliance_id))
            if appliance_id in ids_state[mode]:
                logging.info("Appliance %s is in mode %s, as expected" % (sp, mode))
            else:
                assert_true(False, "Appliance %s is not in expected IDS/IPS state" % sp)

    def get_ids_ips_rules(self, profile="Default", filter="", signatureAction="All", classtype="All", severity="All",
                          affected_products="All", rule_category="All", sign_family="5.x"):
        """
        ids/signatures/rules?profile=Default&filter=&signatureAction=all&classtype=All&severity=All&affected_products=All&rule_category=All
        """
        if sign_family == "5.x" and not profile.endswith("_S5"):
            profile = profile + "_S5"
        self.step.genStep("Fetch rules for profile: %s, filter: %s, signatureAction: %s, "
                          "classtype: %s, severity: %s, affected_products: %s, rule_category: %s"
                          % (
                              profile, filter, signatureAction, classtype, severity, affected_products, rule_category))
        if type(filter) == str:
            filter = filter.replace(' ', '%20')
        url = GmsRestURL.IDS_IPS_RULES % (
            profile, filter, signatureAction, classtype, severity, affected_products, rule_category)
        # IDS_IPS_RULES = "ids/signatures/rules?profile=%s&filter=%s&signatureAction=%s&classtype=%s&severity=%s&affected_products=%s&rule_category=%s" % (profile, Filter, signatureAction, classtype, severity, affected_products, rule_category)
        #url="ids/signatures/rules?profile=Default_S5&signature_family=5.x&filter=&signatureAction=all&classtype=All&severity=All&affected_products=All&rule_category=All"
        if self.gms_beyond_signature_family:
            url = f"{url}&signature_family=5.x"
        rules = getGmsRestSession(url)
        logging.info(f"Total rules present in profile {profile}: {len(rules)}")
        return rules

    def create_signature_profile(self, profile="custom1", oldName=''):
        """
        Create a new custom profile.
        """
        if oldName:
            self.step.genStep("Renaming the profile")
        else:
            self.step.genStep("Creating the signature profile")
        profile_data = getGmsRestSession(GmsRestURL.IDS_SIGNATURES_PROFILES)
        if oldName:     # If oldName is passed with some value, then renaming
            for i in range(len(profile_data)):
                if profile_data[i]['name'] == oldName:
                    del profile_data[i]
                    break
        else:           # crating new profile
            # check if profile already exists, if yes, then delete it, before creating profile with same name
            for i in range(len(profile_data)):
                if profile_data[i]['name'] == profile:
                    del profile_data[i]
                    break
        if self.gms_beyond_signature_family:
            if oldName and not oldName.endswith("_S5"):
                oldName = oldName+"_S5"
                profile = profile + "_S5"
                self.step.genStep("Rename profile %s to %s" % (oldName, profile))
            profile_data.append({'name': profile, 'oldName': oldName, 'config': {}, "signature_family": "5.x"})
        else:
            profile_data.append({'name': profile, 'oldName': oldName, 'config': {}})

        postGmsRestSession(GmsRestURL.IDS_SIGNATURES_PROFILES, profile_data)
        self.step.genInfo("Waiting for 90 seconds for IDS/IPS settings to get pushed to all appliances")
        time.sleep(90)

    def apply_signature_profile_to_appliance(self, sps=None, profile="Default"):
        """
        Applies given profile to given list of appliances.
        """
        self.step.genStep("Apply IDS/IPS Signature Profile to Appliance(s)")
        if not sps:
            sps = self.ids_sps_name
        profile_state = {}
        for sp in sps:
            appliance_id = str(self.getApplianceID(sp))
            app_version = getGmsRestSession(GmsRestURL.APPLIANCE_SW_VERSION % (appliance_id, False))
            active_partition = list(filter(lambda x: (x["active"]), app_version))
            current_version = active_partition[0]["build_version"]
            beyond_sign_family = compareVersion(current_version, self.vxoa_signature_family_from)
            ver_profile=profile
            if beyond_sign_family and not profile.endswith("_S5"):
                ver_profile = profile + "_S5"
            logging.info("Apply profile %s to appliance %s" % (ver_profile, sp))
            if not profile_state.get(ver_profile):
                profile_state = {ver_profile: []}
            profile_state[ver_profile].append(appliance_id)
        putGmsRestSession(GmsRestURL.IDS_PROFILE_STATE, profile_state)

    def verify_appliance_signature_profile(self, sps=None, profile="Default"):
        """
        Verifies if given list of appliances are applied with given profile.
        """
        self.step.genStep("Verify that IDS/IPS Signature Profile Applied to Appliance(s)")
        if not sps:
            sps = self.ids_sps_name
        profile_state = getGmsRestSession(GmsRestURL.IDS_PROFILE_STATE)
        logging.info(profile_state)
        for sp in sps:
            appliance_id = str(self.getApplianceID(sp))
            app_version = getGmsRestSession(GmsRestURL.APPLIANCE_SW_VERSION % (appliance_id, False))
            active_partition = list(filter(lambda x: (x["active"]), app_version))
            current_version = active_partition[0]["build_version"]
            beyond_sign_family = compareVersion(current_version, self.vxoa_signature_family_from)
            ver_profile = profile
            if beyond_sign_family and not profile.endswith("_S5"):
                ver_profile = profile + "_S5"
            logging.info("Verify profile %s is applied to appliance %s" % (ver_profile, sp))
            assert_true(appliance_id in profile_state[ver_profile],
                        "Appliance %s has different profile than %s" % (sp, ver_profile))

    def generate_network_attacks(self,tg_sess=None, trfc_via='http', keyword=None):
        """
        :param trc_via:http/dns
        :param keyword:
        :return:
        """
        #tg_sess = self.src_sess1
        self.step.genStep("Run traffic")
        if trfc_via == "http":
            cmd = "curl -v -A "+ keyword +" www.google.com"
        elif trfc_via == "dns":
            cmd = ("dig @" + lab_credentials.get('ip_0385') + " ") + keyword
        self.step.genInfo("Cmd : "+ cmd)
        #self.src_sess1.execute(cmd)
        cmd_res = tg_sess.execute(cmd)
        self.step.genInfo("Cmd response: " + cmd_res)
        if trfc_via == "http":
            return re.search("Connected to www.google.com \((.*)\) ",cmd_res).group(1)

    def get_events_log_msg_rule_id(self,keyword,sp=None):
        """
        :param keyword:
        :param sp:
        :return: error message to search on var log and id of rule.
        eg: for keyword EELoader it returns: 'ET MALWARE EELoader Malware Packages User-Agent (EELoader)', '2003613'
        """
        #sp = self.sps[0]
        self.step.genStep("Get events msg to verify on suricata log file and rule id for keyword: %s" % keyword)
        cmd = "grep -r "+ keyword +" /etc/suricata/rules/sp.rules"
        self.step.genInfo("Cmd : "+ cmd)
        spsession = self.spsession[sp]
        applianceCliToShell(spsession)
        resp = spsession.execute(cmd)
        applianceShellToCli(spsession)
        self.step.genInfo("res: " + resp)
        #pattern = re.search('msg:\"(.*?)";.*', resp).group(1)
        msg, rule_id = re.search('msg:\"(.*?)";.*sid:(.*?);.*', resp).group(1,2)
        self.step.genInfo("events msg to verify on suricata log file :%s" % msg)
        self.step.genInfo("Rule id : %s" % rule_id)
        return msg, rule_id

    def get_ip(self, tg_sess, domain_name):
        """

        :param domain_name:
        :return:
        """
        #tg_sess=self.src_sess1
        self.step.genStep("Get ip for domain name " + domain_name)
        res = tg_sess.execute("nslookup "+ domain_name)
        ip = re.search("Address:\s+(.*)\r\nName", res).group(1)
        self.step.genInfo(domain_name +" IP is: " + ip)
        return ip

    def verify_ecos_info(self, sp=None, ecos_info_arg = {}):
        """
        Only from VXOA <redacted-ip>, this verification will be skipped for lower builds
        :param sp:
        :param ecos_info_arg:
        Keys: mode, src - vrf, src - zone,  dst - vrf, dst - zone
        mode: ips-performant/ids/ips-inline
        :return:
        """
        self.step.genStep("Going to verify ecos_info based on vxoa version")
        app_nepk = str(self.getApplianceID(sp))
        app_version = getGmsRestSession(GmsRestURL.APPLIANCE_SW_VERSION % (app_nepk, False))
        active_partition = list(filter(lambda x: (x["active"]), app_version))
        current_version = active_partition[0]["build_version"]
        beyond_ecos_info = compareVersion(current_version, self.vxoa_ecos_info_from)
        if not beyond_ecos_info:
            self.step.genInfo(f"Ecos info is available from build : {self.vxoa_ecos_info_from}  so skipping ecos_info verification")
            return True
        ecos_info = {"mode": "", "src-vrf": "Default", "src-zone": "Default", "dst-vrf": "Default",
                    "dst-zone": "Default"}
        ecos_info.update(ecos_info_arg)
        self.step.genStep(f"args: {ecos_info}")
        app_nepk = str(self.getApplianceID(sp))
        events = getGmsRestSession(GmsRestURL.IDS_EVENTS%app_nepk)
        self.step.genInfo("Events: " + str(events))
        latest_event_alert = events[0]['message']
        self.step.genStep("Verify ecos_info")
        for key, val in ecos_info.items():
            assert_true(f"{key}: {val}" in latest_event_alert, f"Error in the verification of ecos_info for {key}: {val}")

    def get_events(self, sp=None):
        """

        :return: no of events present
        """
        self.step.genStep("Get events count")
        #res = getGmsRestSession(GmsRestURL.LICENSE_PORTAL_APPLIANCE)
        #https://<redacted-ip>/gms/rest/appliance/rest?nePk=0.NE&url=idsips/events&_=1678800719110
        #url = "appliance/rest?nePk=0.NE&url=idsips/events"
        app_nepk = str(self.getApplianceID(sp))
        #res = getGmsRestSession("appliance/rest?nePk=0.NE&url=idsips/events")
        events = getGmsRestSession(GmsRestURL.IDS_EVENTS%app_nepk)
        self.step.genInfo("Events: " + str(events))
        self.step.genInfo("Events count: %s" % len(events))
        return len(events)

    def edit_signature_profile(self, profile, rule_id, change_to,profile_4x=False):
        """
        :param profile:
        :param rule_id:
        :param change_to:allow/drop/inspect
        :profile_4x=False/True
        :return:
        """
        if not profile_4x and self.gms_beyond_signature_family and not profile.endswith("_S5"):
            profile = profile + "_S5"
        self.step.genStep("Edit signature profile rule %s on profile name %s action to %s" % (rule_id, profile, change_to))
        profile_data = getGmsRestSession(GmsRestURL.IDS_SIGNATURES_PROFILES)
        self.step.genInfo("Profile data  %s" % profile_data)
        for profiles in profile_data:
            if profiles["name"] == profile:
                #{'type': 'ids', 'name': 'profile1', 'config': {'allow': ['2000345'], 'drop': ['2000026', '2000345'], 'inspect': []}, 'oldName': ''}
                [profiles["config"][action].remove(rule_id) for action in profiles["config"].keys() if rule_id in profiles['config'][action]]
                if profiles["config"].get(change_to):
                    profiles["config"][change_to].append(rule_id)
                else:
                    profiles["config"][change_to] = [rule_id]
        self.step.genInfo("Profile_data to post %s"%profile_data)
        postGmsRestSession(GmsRestURL.IDS_SIGNATURES_PROFILES, profile_data)
        time.sleep(100)

    def verify_signature_profile_edited_rule_id(self,rule_id, changed_to, sp):
        """
        :param rule_id:
        :param changed_to:
        :param sp:
        """
        self.step.genInfo("Rule id : %s" % rule_id)
        self.step.genStep("Verifying rule id %s is changed to %s" % (rule_id, changed_to))
        #cmd = "cat /var/opt/tms/idsips/ipsChangeSidAction"
        cmd = f"grep -r {rule_id} /var/opt/tms/idsips/ipsChangeSidAction"
        spsession = self.spsession[sp]
        applianceCliToShell(spsession)
        if changed_to == 'allow':
            cmd = f"grep -r {rule_id} /etc/suricata/rules/sp.rules"
        self.step.genInfo("Cmd : " + cmd)
        resp = spsession.execute(cmd)
        applianceShellToCli(spsession)
        self.step.genInfo("res: " + resp)
        if changed_to == "allow":
            assert_true(resp.startswith("#"), "Rule %s is not changed to allow"%rule_id)
        else:
            assert_true(rule_id+'|'+changed_to in resp, "Rule_id %s is not changed to %s"%(rule_id, changed_to))

    def delete_signature_profile(self, profile):
        """
        delete a new custom profile.
        """
        if self.gms_beyond_signature_family and not profile.endswith("_S5"):
                profile = profile + "_S5"
        self.step.genStep("Delete signature profile named %s" % profile)
        profile_data = getGmsRestSession(GmsRestURL.IDS_SIGNATURES_PROFILES)
        for data in profile_data:
            if data["name"] == profile:
                req_index = profile_data.index(data)
                profile_data.pop(req_index)
        postGmsRestSession(GmsRestURL.IDS_SIGNATURES_PROFILES, profile_data)

    def configureSecurityPolicies(self, secmaps={}, sps=None):
        appliancePostBySp(RestURL.SECURITY_MAPS, secmaps, sps)

    def verifyTunnelsUpCount(self, spsession, max_tun, loops=10, interval=10, passthroughinclude=False):
        # Verify tunnels are created and up - active
        # The number of "Up - Active" should be equal to the number of tunnels
        logging.info("Verify expected number of tunnels are created and up/active on %s." % spsession.hostname)
        enough_tunnels = False
        for j in range(loops):
            logging.info("loops: %s, executing show tunnel summary on %s" % (j, spsession.hostname))
            response = spsession.execute("show tunnel summary")
            count1 = response.count("Up - ")
            count2 = len(re.findall("passThrough_.*Up - ", response))
            if passthroughinclude:
                count = count1
                logging.info("%s tunnels are created and up/active on %s." % (count, spsession.hostname))
            else:
                count = count1 - count2
                logging.info("%s tunnels are created and up/active except passThrough tunnels on %s; "
                             "Expected: %s number of tunnels" % (count, spsession.hostname, max_tun))
            if count >= max_tun:
                enough_tunnels = True
                break
            time.sleep(interval)
        assert_true(enough_tunnels, "Expected number of up tunnels are not setup on %s." % spsession.hostname)

    def verifylogging(self, session=None, sp=None, log_enable=True):
        self.clear_buffer(session)
        self.clearLogs()
        time.sleep(5)
        if sp == None:
            sp = self.sps[0]

        #ecv_logs = self.tgs[0]['tgsess'].execute('tail -n 20 /var/log/messages | grep %s' % sp['name'])
        tg_cli_execute = ["pkill tail","> /etc/out.txt","tail -f -n 1 /var/log/messages | grep %s >> /etc/out.txt&"%sp['name'],"cat /etc/out.txt"]

        for cli_cmd in tg_cli_execute:
            self.clear_buffer(session)
            out = session.execute(cli_cmd)
        '''
        out= session.execute("pkill tail")
        logger.info(out)
        out= session.execute("> /etc/out.txt")
        logger.info(out)
        out1=session.execute("tail -f -n 1 /var/log/messages | grep %s >> /etc/out.txt&"%sp['name'])
        logger.info(out1)
        time.sleep(2)
        ecv_logs = session.execute("cat /etc/out.txt")
        '''
        ecv_logs = out
        logger.info(ecv_logs)

        if log_enable:
            self.step.genInfo("Verify log file that it has logs from %s" % sp['name'])
            assert_true(ecv_logs)
            self.step.genInfo("Logs from %s is present in remote server log" %sp['name'])
        else:
            self.step.genInfo("Verify log file that it has no logs from %s" % sp['name'])
            assert_false(ecv_logs)
            self.step.genInfo("Logs from %s is not present in remote server log as expected" % sp['name'])

    def get_ids_ips_stats(self, spsession):
        ret_val = {}
        applianceCliToShell(spsession)
        spsession.execute('cd /var/log/suricata/stats/')
        output = spsession.execute("ls ips-tunneld-stats*")
        output = output.split(" ")
        ips_tunneld_stats_file = output[-1]  # last file
        file_contents = spsession.execute("cat %s" % ips_tunneld_stats_file)
        match = re.search("ips.flow_drop_count *\| *Total *\| *([0-9]+)", file_contents)
        ret_val['ips.flow_drop_count'] = match.group(1)

        counters_in_stats = ['capture.kernel_packets', 'decoder.pkts', 'decoder.bytes', 'decoder.ipv6', 'decoder.ethernet', 
                   'decoder.tcp', 'decoder.udp', 'decoder.avg_pkt_size', 'decoder.max_pkt_size', 'flow.tcp', 'flow.udp', 
                   'decoder.event.ipv6.icmpv4', 'tcp.sessions', 'tcp.syn', 'tcp.synack', 'tcp.rst', 'tcp.stream_depth_reached', 
                   'tcp.overlap', 'detect.alert', 'app_layer.tx.http', 'app_layer.flow.tls', 'app_layer.flow.dns_udp', 'app_layer.tx.dns_udp', 
                   'flow_mgr.closed_pruned', 'flow_mgr.est_pruned', 'flow.spare', 'flow_mgr.rows_checked', 'flow_mgr.rows_skipped', 
                   'tcp.memuse', 'tcp.reassembly_memuse', 'flow.memuse']

        output = spsession.execute("ls stats*")
        output = output.split(" ")
        stats_file = output[-1]   # last file
        file_contents = spsession.execute("cat %s" % stats_file)
        for counter in counters_in_stats:
            match = re.search("%s *\| *Total *\| *([0-9]+)" % counter, file_contents)
            try:
                ret_val['%s' % counter] = int(match.group(1))
            except AttributeError:
                # If any counter is not listed, then values is assumed to be 0
                ret_val['%s' % counter] = 0
        return ret_val

    def bulk_edit_signature_profile_verify(self, profile, change_to, sp):
        """

        :param profile:
        :param action: allow/drop/inspect
        :param sp:
        :return:
        """
        if self.gms_beyond_signature_family and not profile.endswith("_S5"):
            profile = profile + "_S5"
        all_rules = self.get_ids_ips_rules(profile=profile)
        all_rule_ids = [rule['id'] for rule in all_rules]
        total_rules = len(all_rule_ids)
        self.step.genStep("bulk Edit signature profile on profile name %s to %s" % (profile, change_to))
        self.step.genStep(f"Total rules present in profile {profile}: {total_rules}")
        profile_data = getGmsRestSession(GmsRestURL.IDS_SIGNATURES_PROFILES)
        self.step.genInfo("Profile data  %s" % profile_data)
        for profiles in profile_data:
            if profiles["name"] == profile:
                profiles["config"] = {change_to : all_rule_ids}
        #self.step.genInfo("Profile_data to post %s"%profile_data)
        postGmsRestSession(GmsRestURL.IDS_SIGNATURES_PROFILES, profile_data)
        time.sleep(80)

        if change_to != "allow": #In case of allow case would fail in flow verification in case of an issue
            spsession = self.spsession[sp]
            applianceCliToShell(spsession)

            req_cmd = "grep -r "+change_to+" /var/opt/tms/idsips/ipsChangeSidAction | wc -l"
            resp = spsession.execute(req_cmd)
            self.step.genInfo("res: " + resp)
            assert_equal(int(resp), total_rules, "Not all the rules changed to %s" % change_to)
            applianceShellToCli(spsession)

    def set_default_signature_profile(self):
        """
        Set signature profile to default.
        :return:
        """
        def_profile = "Default"
        self.apply_signature_profile_to_appliance(self.ids_sps_name, def_profile)
        if self.gms_beyond_signature_family:
            self.set_default_6x_engine_signature_profile()
            return
        default_signature_profile = [{"type": "ids", "name": "Default", "config": {"allow": []}, "oldName": ""}]
        self.step.genStep("Set signature profile to default")
        postGmsRestSession(GmsRestURL.IDS_SIGNATURES_PROFILES, default_signature_profile)

    def set_default_6x_engine_signature_profile(self):
        """
        Set signature profile to default for both 4x and 5x signature family.
        :return:
        """
        default_signature_profile = [
            {"type": "ids", "name": "Default", "config": { "allow": []}, "signature_family": "4.x"},
            {"type": "ids", "name": "Default_S5", "config": { "allow": []}, "signature_family": "5.x"}
        ]
        self.step.genStep("Set signature profile to default")
        postGmsRestSession(GmsRestURL.IDS_SIGNATURES_PROFILES, default_signature_profile)


    def addLabels(self):
        self.step.genStep("Add labels to interfaces.")
        for i, sp in enumerate(self.sps):
            cmds = [x for x in sp['init_script'].splitlines() if 'system rout' in x]
            list(map(lambda x: self.spsessions[i].execute(x), cmds))
            self.spsessions[i].execute("write memory")

    def get_ips_drop_count(self,sp=None):
        """
        :return: no of events present
        """
        self.step.genStep("Get ips flow drop count")
        # https://<redacted-ip>/gms/rest/appliance/rest?nePk=0.NE&url=idsips/stats&from=1683610344324&_=1683610159948
        # url = "appliance/rest?nePk=0.NE&url=idsips/stats"
        app_nepk = str(self.getApplianceID(sp))
        drop_count = getGmsRestSession(GmsRestURL.IDS_IPS_STATS % app_nepk)
        res_list = []
        for i in drop_count:
            if drop_count[i].get("ips") and drop_count[i]["ips"].get("flow_drop_count"):
                res_list.append(int(drop_count[i]["ips"]["flow_drop_count"]))
        self.step.genInfo("IPS flow drop count: " + str(res_list))
        assert_not_equal(res_list, [])
        return max(res_list)

    def get_audit_logs(self, start_time=None, end_time=None, limit=100, log_level=1, duration=5):
        url = "action?startTime=%d&endTime=%d&limit=%d&logLevel=%d&&"
        if start_time == None and end_time == None:
            end_time = time.time()
            start_time = end_time - duration * 60
        result = getGmsRestSession(url % (start_time * 1000, end_time * 1000, limit, log_level))
        end_date_time = datetime.datetime.fromtimestamp(end_time).strftime("%Y-%m-%d %H:%M:%S")
        start_date_time = datetime.datetime.fromtimestamp(start_time).strftime("%Y-%m-%d %H:%M:%S")
        self.step.genInfo("Start Time:%s,End Time:%s" % (start_date_time, end_date_time))
        for log in result:
            self.step.genInfo(log)
        return result

    def find_in_audit_logs(self, audit_logs=None, name=None, result=None, hostName=None):
        search_string = "name in alog['name']"
        if result:
            search_string += " and result in alog['result']"
        if hostName:
            search_string += " and hostName == alog['hostName']"
        taskStatus = 'COMPLETED'
        search_string += "and taskStatus == alog['taskStatus']"
        for alog in audit_logs:
            if eval(search_string):
                return True
        return False
    def kill_suricata(self, sp):
        spsession = self.spsession[sp]
        applianceCliToShell(spsession)
        pid1 = spsession.execute('pgrep -d "," Suricata-Main')
        spsession.execute("kill -9 %s" % pid1)
        time.sleep(5)
        pid2 = spsession.execute('pgrep -d "," Suricata-Main')
        applianceShellToCli(spsession)
        assert_true(int(pid2) > int(pid1), "Suricata-Main process got restarted after it got killed")

    def configurePassthroughShaped(self):
        self.deleteroutemap()
        self.step.genStep("Add a new higher priority route policy Set Action to Pass-through-Shaped")
        cmds = ["route-map map1 10 match protocol ip any any",
                "route-map map1 10 set pass-through shaped"]
        #for spsession in self.spsessions[:4:2]: ##sp[0] ecva, sp[2] ecvc will come
        for spsession in self.spsessions: ##sp[0] ecva, sp[2] ecvc will come
            for cmd in cmds:
                spsession.execute(cmd)
        return

    def configurePassthroughUnshaped(self):
        self.deleteroutemap()
        self.step.genStep("Add a new higher priority route policy Set Action to Pass-through-Unshaped")
        cmds = ["route-map map1 10 match protocol ip any any",
                "route-map map1 10 set pass-through unshaped"]
        for spsession in self.spsessions:
            for cmd in cmds:
                spsession.execute(cmd)
        return

    def deleteroutemap(self):
        self.step.genStep("Delete route map map1 10")
        #for spsession in self.spsessions[:4:2]: ##sp[0] ecva, sp[2] ecvc will come
        for spsession in self.spsessions: ##sp[0] ecva, sp[2] ecvc will come
                spsession.execute("no route-map map1 10")

    def get_rule_keyword(self,trfc_type,action,sp_name,profile_name):
        """

        :param trfc_type: http/dns
        :param action: drop/alert
        :return: suitable keyword with msg and rule id.
        """
        available_keywords = self.drive_data[f"{trfc_type}_keywords"]
        appliance_id = str(self.getApplianceID(sp_name))
        app_version = getGmsRestSession(GmsRestURL.APPLIANCE_SW_VERSION % (appliance_id, False))
        active_partition = list(filter(lambda x: (x["active"]), app_version))
        current_version = active_partition[0]["build_version"]
        beyond_sign_family = compareVersion(current_version, self.vxoa_signature_family_from)
        if beyond_sign_family and not profile_name.endswith("_S5"):
            profile_name = profile_name + "_S5"
        entire_rules_data = self.get_ids_ips_rules(profile=profile_name)
        for i in range(len(available_keywords)):
            rule_keyword = random.choice(available_keywords)
            available_keywords.remove(rule_keyword)
            try:
                msg, rule_id = self.get_events_log_msg_rule_id(rule_keyword, sp=sp_name)
            except:
                self.step.genStep(f"Keyword {rule_keyword} not found so moving to another keyword")
                continue
            for ele in entire_rules_data:
                if str(ele["id"]) == rule_id:
                    if ele["action"] == action:
                        self.step.genStep(f"Keyword {rule_keyword} id {rule_id} and msg {msg} and action is {action} and trffic type {trfc_type}")
                        return rule_keyword, msg, rule_id
                    else:
                        self.step.genStep(f"Keyword {rule_keyword} id {rule_id} and msg {msg}  traffic type {trfc_type} but action is not {action} but it is {ele['action']}")
                        break

    def clear_config(self):
        # Testcase specific teardown will override this
        pass

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.clear_config()
            self.abortTraffic()
            self.resetFlows()
            for src_sess in self.all_src_sess:
                src_sess.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def modify_mtu(self, mtu):
        self.step.genStep(f"Change mtu to {mtu} through out the path")
        self.src_sess1.execute(f"ifconfig {self.drive_data['src_tg_iface'][0]} mtu {mtu}")
        logging.info(self.src_sess1.execute(f"ifconfig {self.drive_data['src_tg_iface'][0]}"))
        self.spsession_ecv1.execute(f"interface {self.drive_data['ecv1_lan_iface'][0]} mtu {mtu}")
        self.spsession_ecv1.execute(f"interface {self.drive_data['ecv1_wan_iface'][0]} mtu {mtu}") #wan0 iface
        self.wanem_session.execute(f"ifconfig {self.drive_data['wanem_iface1'][0]} mtu {mtu}")
        logging.info(self.wanem_session.execute(f"ifconfig {self.drive_data['wanem_iface1'][0]}"))
        self.wanem_session.execute(f"ifconfig {self.drive_data['wanem_iface2'][0]} mtu {mtu}")
        logging.info(self.wanem_session.execute(f"ifconfig {self.drive_data['wanem_iface2'][0]}"))
        self.spsession_ecv2.execute(f"interface {self.drive_data['ecv2_wan_iface'][0]} mtu {mtu}")  #wan0
        self.spsession_ecv2.execute(f"interface {self.drive_data['ecv2_lan_iface'][0]} mtu {mtu}") #lan1
        self.dst_sess1.execute(f"ifconfig {self.drive_data['dst_tg_iface'][0]} mtu {mtu}")
        logging.info(self.dst_sess1.execute(f"ifconfig {self.drive_data['dst_tg_iface'][0]}"))

    def tunnel_mtu(self,mtu):
        #tunnel settings for IMET1  MPLS1 to set MTU as 1500 MTU
        self.step.genStep(f"Change mtu to {mtu} for tunnel ")
        self.label_ids = self.get_label_ids(self.drive_data['dep_labels'][0:2])
        self.tunnel_settings = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        for label_id in self.label_ids:
            self.tunnel_settings["settings"][label_id]['autoMtu'] = False
            self.tunnel_settings["settings"][label_id]['mtu'] = mtu
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, self.tunnel_settings)

    def tunbug_results(self,mode, reset=False):
        """
        mode = ids/ips/inline
        """
        self.step.genStep("get tunbug result")
        indexes = {"ids": 0, "ips": 1, "inline": 2}
        if reset:
            tunbug_gv_res1 = self.spsession_ecv1.execute("tunbug gv")
            pkts_counter_res1 = re.findall('Packets Sent Counter.*:\s+(\d+)', tunbug_gv_res1)
            #['63823505', '99140004', '0']  --> ids ips-P ips-I
            self.step.genInfo("tunbug_gv_res1:\n Packets Sent Counter: " + str(pkts_counter_res1))
            self.step.genStep("Reset counters")
            self.spsession_ecv1.execute("tunbug gw")
        tunbug_gv_res2 = self.spsession_ecv1.execute("tunbug gv")
        pkts_counter_res2 = re.findall('Packets Sent Counter.*:\s+(\d+)', tunbug_gv_res2)
        pkts_on_tap_counter = re.findall('Packets sent on .*_tap4096 Counter.*:\s+(\d+)', tunbug_gv_res2)
        self.step.genInfo("tunbug_gv_res1:\n Packets Sent Counter: " + str(pkts_counter_res2)) ##[] or [count]
        if reset:
            assert_true(int(pkts_counter_res1[indexes[mode]]) > int(pkts_counter_res2[indexes[mode]]), "Packets Sent Counter: is not reset")
        jumbo_frames_count = re.findall('Jumbo Packets sent by pdatapath cpu id .*:\s+(\d+)',
                                               tunbug_gv_res2)   ##[] or [count]
        if jumbo_frames_count:
            jumbo_frames_count = jumbo_frames_count[0]
        else:
            jumbo_frames_count = 0
        if pkts_on_tap_counter:
            pkts_on_tap_counter = pkts_on_tap_counter[0]
        else:
            pkts_on_tap_counter = 0
        self.step.genInfo(f"Packets count on tap interface: {pkts_on_tap_counter}")
        self.step.genInfo(f"Jumbo  frames count: {jumbo_frames_count}")
        return int(pkts_on_tap_counter), int(jumbo_frames_count)

    def send_icmp(self, mode, src_sess, dest_ip, pkts=1, pkt_loss ="no"):
        """

        :param mode: normal/malicious
        :return:
        """
        if pkt_loss == "no":
            pkt_loss = " 0%"
        if mode == 'normal':
            cmd = f"ping -s  {self.bytes} {dest_ip} -c {pkts}"
        elif mode == "malicious":
            cmd = f"ping -s  {self.bytes} {dest_ip} -c {pkts} -p 48656c6c6f2c576f726c64"
            logging.info(cmd)
        ping_resp = src_sess.execute(cmd) #padded bytes to match traffic
        logging.info(f"ping_resp: \n{ping_resp}")
        assert_true(f"{pkt_loss} packet loss" in ping_resp, f"{pkt_loss} packet loss not there in ping response")
        bytes_sent = re.search(f"PING {dest_ip}.*{self.bytes}\((\d+)\).*", ping_resp).group(1)
        assert_true(bytes_sent > self.bytes, f"Transferred bytes are not: {self.bytes}")
        return bytes_sent


    ######################### THE BELOW METHODS ARE FOR IDPS SIGNATURE SANITY ,BE CAUTIOUS WHILE CHANGING ANYTHING #########################


    def get_curr_time_epoch(self):
        self.step.genInfo(
            "current date and time is %s " % subprocess.check_output("date -u", shell=True).decode().strip())
        self.start_time_utc = subprocess.check_output("date -u", shell=True).decode().strip()
        get_epoch = int(subprocess.check_output("date +%s -u", shell=True).decode().strip())
        self.step.genInfo("current time in epoch is %s" % get_epoch)
        return get_epoch

    def check_and_regenerate_suricata_log_entries(self, sp):
        try:
            pattern_to_search = "1 rule files processed. "
            self.check_suricata_log_file(sp, expected_pattern=pattern_to_search)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
            self.start_time_in_epoch = self.get_curr_time_epoch()
            time.sleep(20)
            self.kill_suricata_main(sp)
            time.sleep(60)
            self.check_suricata_log_file(sp, expected_pattern=pattern_to_search)

    def kill_suricata_main(self, sp):
        spsession = self.spsession[sp]
        applianceCliToShell(spsession)
        pid1 = spsession.execute('pgrep -d "," Suricata-Main')
        pid1 = pid1.lstrip()
        self.step.genInfo(f"Suricata Pid  is :  {pid1}")
        spsession.execute("kill -9 %s" % pid1)
        time.sleep(15)
        pid2 = spsession.execute('pgrep -d "," Suricata-Main')
        pid2 = pid2.lstrip()
        self.step.genInfo(f"New Suricata Pid  after restart is :  {pid2}")
        applianceShellToCli(spsession)
        assert_true(pid2 != "", "Waited for 15 seconds and Suricata-Main process did not get restarted after being killed")

    def get_sqajira_api_token(self):
        SQAJIRA_API_TOKEN = os.environ.get("SQAJIRA_API_TOKEN", "")
        if not SQAJIRA_API_TOKEN:
            logger.error("SQAJIRA_API_TOKEN is not set in environment variable.")
            sys.exit(1)
        return SQAJIRA_API_TOKEN
        # pythonpath = os.environ.get("PYTHONPATH", "")
        # toolspath = next(
        #     (path for path in pythonpath.split(":") if
        #      # "/test_tools" in path or ("/tools" in path and "selenium" not in path)),
        #     "/test_tools" in path or "/pytest-tools" in path or ("/tools" in path and "selenium" not in path)),
        #     None
        #
        # )
        # if toolspath is None:
        #     logger.error("toolspath is empty. please check the pythonpath")
        #     sys.exit(1)
        # file_name = os.path.join(toolspath, 'api_keys', 'SQAJIRA_API_TOKEN')
        # try:
        #     with open(file_name, 'r') as file:
        #         return file.read()
        # except FileNotFoundError:
        #     print(f"File not found: {file_name}")
        # except Exception as e:
        #     print(f"An error occurred: {e}")

    def jira_login(self, por_jira="SWST-19"):
        JIRA_SERVER = os.getenv("JIRA_URL")
        JIRA_USER = os.getenv("JIRA_USER")
        #JIRA_API_TOKEN = self.get_sqajira_api_token()  # Generate from Jira API settings
        JIRA_API_TOKEN = os.getenv("JIRA_SQA_API_TOKEN")


        # Authenticate with Jira
        # jira = JIRA(server=JIRA_SERVER, basic_auth=(JIRA_USER, JIRA_API_TOKEN))
        self.jira = JIRA(basic_auth=(JIRA_USER, JIRA_API_TOKEN), options={'server': JIRA_SERVER, 'verify': False})

        # Issue ID or Key (e.g., "PROJ-123")
        # issue_key = os.getenv("JIRA_ID")
        issue_key = por_jira
        self.step.genInfo("JIRA ID is %s" % issue_key)

        # Add comment
        # jira.add_comment(issue_key, comment_text)
        jira_issue = self.jira.issue(issue_key)
        return jira_issue

    def create_new_description(self, event_log, application="NA",rule_id="NA"):
        # Input string
        if event_log is None:
            self.step.genInfo("event_log is None")
            values = [[rule_id,application, "Fail", "Fail", "Fail", "Fail", "Fail", "Fail"]]
        else:
            log_entry = event_log

            # Regular expression pattern
            pattern = r"\[(Drop)\].*?ecos_info:\s*{\s*mode:\s*([^,]+),\s*src-vrf:\s*([^,]+),\s*src-zone:\s*([^,]+),\s*dst-vrf:\s*([^,]+),\s*dst-zone:\s*([^}]+)"

            # Matching
            match = re.search(pattern, log_entry)

            if match:
                drop, mode, src_vrf, src_zone, dst_vrf, dst_zone = match.groups()
                values = [[rule_id,application, drop, mode, src_vrf, src_zone, dst_vrf, dst_zone]]
                self.step.genInfo(tabulate(values, tablefmt="jira"))
            else:
                values = [[rule_id,application, "Fail", "Fail", "Fail", "Fail", "Fail", "Fail"]]
                self.step.genInfoint("No match found.")
        new_description = "\n\t\t" + tabulate(values, tablefmt="jira")
        return new_description

    def update_results_to_jira_description(self, new_description="NA", jira_input="2609"):
        issue_key = jira_input
        self.step.genInfo("JIRA ID is %s" % issue_key)

        # Add comment
        # jira.add_comment(issue_key, comment_text)
        jira_issue = self.jira_login(por_jira=jira_input)
        updated_description = jira_issue.fields.description + new_description if jira_issue.fields.description else new_description
        jira_issue.update(description=updated_description)

    def check_suricata_log_file(self, sp=None, expected_pattern=None, pattern_present=True, lines=0,
                                capture_logs=False):
        if sp is None:
            sp = self.sp1['name']
        self.step.genStep(
            "Verifying log pattern -->> %s <<-- in suricata logs in the appliance %s\n" % (expected_pattern, sp))
        if lines == 0:
            cmd = "cat /var/log/suricata/suricata.log |  grep  \"" + expected_pattern + "\""
        else:
            cmd = "tail -" + lines + " /var/log/suricata/suricata.log"
        spsession = self.spsession[sp]
        applianceCliToShell(spsession)
        self.app_curr_time = spsession.execute("date")
        self.resp = spsession.execute(cmd)
        applianceShellToCli(spsession)
        self.app_time_zone = self.app_curr_time.split(" ")[-2]
        self.step.genInfo("DEBUG : appliance time zone is : %s " % self.app_time_zone)
        self.step.genInfo("length of lines capture using : %s : are --> %s \n\n " % (cmd,len(self.resp)))
        self.step.genInfo("Logs are \n\n %s \n\n " % self.resp)
        if capture_logs  and not self.resp:
            assert_false(pattern_present,"No logs found for -- %s -- in suricata log file" % expected_pattern)

        log_found = False
        for line in self.resp.splitlines():

            self.step.genInfo("%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%")
            self.step.genInfo("DEBUG : log line is -- \n %s \n" % line)
            self.step.genInfo("%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%")

            if "7.x" in self.upstream_family  and  "Suricata-Main" in line:
                log_timestamp = [line.split(" ")[3], line.split(" ")[4]]
                log_timestamp_formatted = line.split(" ")[3]
            elif "Suricata-Main" in line:
                log_timestamp = [line.split(" ")[3], line.split(" ")[4]]
                log_timestamp_formatted = line.split(" ")[3]
            else:
                log_timestamp = [line.split(" ")[0], line.split(" ")[2]]
                log_timestamp_formatted = "-".join(log_timestamp[0].replace("/", "-").split("-")[::-1])
            self.step.genInfo("DEBUG :  log_timestamp variable is  : %s" % log_timestamp)
            self.step.genInfo("DEBUG :  log date is : %s   %s" % (log_timestamp_formatted, log_timestamp[1]))

            cmd_2_convert_2_epoch = "date -d \"" + log_timestamp_formatted + " " + log_timestamp[
                1] + " " + self.app_time_zone + "\" +%s"
            cmd_3_convert_2_utc = "date -d \"" + log_timestamp_formatted + " " + log_timestamp[
                1] + " " + self.app_time_zone + "\" -u"
            self.step.genInfo("\n DEBUG :  cmd_2_conver_2_epoch : %s \t cmd_3_convert_2_utc : %s \n" % (cmd_2_convert_2_epoch,cmd_3_convert_2_utc))
            self.log_time_converted_to_epoch = int(
                subprocess.check_output(cmd_2_convert_2_epoch, shell=True).decode().strip())
            self.log_timestamp_utc = subprocess.check_output(cmd_3_convert_2_utc, shell=True).decode().strip()

            # self.step.genInfo("log date after converting to epoch is :  %s" % self.log_time_converted_to_epoch)
            self.step.genInfo("check if %s > %s \n" % (self.log_time_converted_to_epoch, self.start_time_in_epoch))
            if (self.log_time_converted_to_epoch > (self.start_time_in_epoch)):
                self.step.genStep("Latest Log is matched -->> %s\n" % line)
                if self.update_desc is None:
                    self.update_desc = "\nSuricata.logs : \n\n" + line + "\n\n"
                    self.update_results_to_jira_description(self.update_desc, jira_input=self.portal_jira_id)
                self.step.genInfo("Timestamp in the suricata log  is : %s and in epoch is %s\n" % (
                    self.log_timestamp_utc, self.log_time_converted_to_epoch))
                self.step.genInfo("Timestamp at the start of test is : %s and in epoch is %s\n" % (
                    self.start_time_utc, self.start_time_in_epoch))
                self.step.genInfo("Timestamp delta on latest log is :  %s seconds \n" % (
                            self.log_time_converted_to_epoch - self.start_time_in_epoch))
                log_found = True
                if capture_logs:
                    capture_cmd = "cat /var/log/suricata/suricata.log |  grep -A 500 \"" + line + "\" "
                    spsession = self.spsession[sp]
                    applianceCliToShell(spsession)
                    self.full_logs = spsession.execute(capture_cmd)
                    applianceShellToCli(spsession)
                    self.step.genInfo(
                        "Pattern match status  for pattern -->> %s <<-- is : %s" % (expected_pattern, log_found))
                    self.step.genInfo(
                        "Ignoring assert condition to avoid pytest error in case of capture_logs is True & pattern not found    ")
                    self.step.genInfo(
                        "\n\n###### DEBUG : In tearDown  -Start of Logs ################################################################################\n\n")
                    self.step.genInfo("Full logs are \n\n %s \n\n " % self.full_logs)
                    self.step.genInfo(
                        "\n\n###### DEBUG : In tearDown - End of Logs ################################################################################\n\n")
                    break
            log_timestamp.clear()

        if not capture_logs:
            if pattern_present:
                assert_true(log_found == pattern_present,
                            "No Matching logs found for -- %s -- in the latest  timestamp" % expected_pattern)
            else:
                assert_true(log_found == pattern_present,
                            "ERROR logs found for -- %s -- in the latest  timestamp" % expected_pattern)
            self.step.genInfo("Verified pattern -->> %s <<-- in suricata \n" % expected_pattern)

    def get_events_sp(self, sp=None):
        """

        :return: no of events present
        """
        self.step.genStep("Get events from GMS ")
        app_nepk = str(self.getApplianceID(sp))
        events = getGmsRestSession(GmsRestURL.IDS_EVENTS % app_nepk)
        self.step.genInfo("Events: " + str(events))
        self.step.genInfo("Events count: %s" % len(events))
        return events

    def playtcpreplay(self, rule, intf):
        self.tgs[0]['tgsess'].execute("cd /root/pcap_replay/" + rule + "/unid ")
        result = self.tgs[0]['tgsess'].execute("tcpreplay --loop=2 --intf1=" + intf + " -p 100 output.pcap ")
        return result

    def get_ids_ips_api_key(self):
        IDS_IPS_SIGNATURE_API_TOKEN = os.environ.get("IDS_IPS_SIGNATURE_API_TOKEN", "")
        if not IDS_IPS_SIGNATURE_API_TOKEN:
            logger.error("IDS_IPS_SIGNATURE_API_TOKEN is not set in environment variable.")
            sys.exit(1)
        return IDS_IPS_SIGNATURE_API_TOKEN
        # pythonpath = os.environ.get("PYTHONPATH", "")
        # toolspath = next(
        #     (path for path in pythonpath.split(":") if
        #      # "/test_tools" in path or ("/tools" in path and "selenium" not in path)),
        #      "/test_tools" in path or "/pytest-tools" in path or ("/tools" in path and "selenium" not in path)),
        #     None
        # )
        #
        # if toolspath is None:
        #     logger.error("toolspath is empty. please check the pythonpath")
        #
        # file_name = os.path.join(toolspath, 'api_keys', 'IDS_IPS_SIGNATURE_API_TOKEN')
        #
        # try:
        #     with open(file_name, 'r') as file:
        #         return file.read()
        # except FileNotFoundError:
        #     print(f"File not found: {file_name}")
        # except Exception as e:
        #     print(f"An error occurred: {e}")

    def check_suricata_signature_version(self, sps=None):
        self.step.genStep("Check suricata signature version used on appliances\n")
        if not sps:
            sps = self.ids_sps_name
        cmd = "cat /etc/suricata/ecorg_signature_version"
        # suricata_versions = {[]
        for sp in sps:
            spsession = self.spsession[sp]
            applianceCliToShell(spsession)
            suricata_ver = spsession.execute(cmd)
            applianceShellToCli(spsession)
            pattern = r"((\d+)-[a-z]+-[a-z]+)"
            # Match the pattern
            match = re.search(pattern, suricata_ver)
            if match:
                self.step.genInfo(match.group(1))
                self.step.genInfo(match.group(2))
            logger.info(
                "\n********** suricata signature version used on applianc %s: %s **********\n" % (sp, match.group(2)))
        return match.group(2)

    def ids_ips_drop_rules_app_Sid_Action(self, sps=None):
        self.step.genStep("Check total drop rules of active signature on appliances\n")
        if not sps:
            sps = self.ids_sps_name
        cmd = "cat /var/opt/tms/idsips/ipsChangeSidAction  | grep -c drop "
        for sp in sps:
            spsession = self.spsession[sp]
            applianceCliToShell(spsession)
            drop_rules = spsession.execute(cmd)
            applianceShellToCli(spsession)
            logger.info("\n**********  total drop rules of active signature on appliance %s: %s **********\n" % (
            sp, drop_rules))
        return drop_rules

    def ids_ips_all_rules_app_sp_rules(self, sps=None):
        self.step.genStep("Check total rules of active signature on appliances from  /etc/suricata/rules/sp.rules\n")
        if not sps:
            sps = self.ids_sps_name
        cmd = "awk '{ print $1 }' /etc/suricata/rules/sp.rules | grep -c alert"
        for sp in sps:
            spsession = self.spsession[sp]
            applianceCliToShell(spsession)
            all_rules = spsession.execute(cmd)
            applianceShellToCli(spsession)
            logger.info(
                "\n**********  total rules of active signature on appliances %s: %s **********\n" % (sp, all_rules))
        return all_rules

    def read_csv_file(self, file_path):
        """Read and parse CSV file."""
        return pd.read_csv(file_path)

    def extract_csv_keys_and_actions(self, csv_data):
        """Extract keys from any row and action values from the second column in CSV data."""
        keys_actions = {}
        for _, row in csv_data.iterrows():
            if len(row) > 1:
                key = row.iloc[0]
                action = row.iloc[1]
                keys_actions[str(key)] = action
        return keys_actions

    def read_json_file(self, file_path):
        """Read and parse JSON file."""
        with open(file_path, 'r', encoding='utf8') as file:
            return json.load(file)

    def read_rules_file(self, file_path):
        cmd1 = "awk '{ print $1 }' " + file_path + "  | grep -c drop "
        cmd2 = "awk '{ print $1 }' " + file_path + "  | grep -c alert "
        drop_rules_file = subprocess.check_output(cmd1, shell=True)
        inspect_rules_file = subprocess.check_output(cmd2, shell=True)
        total_rules_file = int(drop_rules_file.decode().strip()) + int(inspect_rules_file.decode().strip())
        return [drop_rules_file.decode().strip(), inspect_rules_file.decode().strip(), total_rules_file]

    def update_rule_details_to_mongodb(self, sign_fam=None, sign_ver=None, sign_val=None):
        self.step.genInfo(
            "\n\n\n############################### DISPLAY Signature version rules delta ####################################################\n\n\n")
        self.step.genInfo("Connecting to mongodb server")
        client = MongoClient("mongodb://localhost:27017/")  # Change if your MongoDB is on a different host
        # Select the database
        self.step.genInfo("Swithcing to my db :- idsips")
        db_name = "idsips"  # Replace with your database name
        db = client[db_name]

        self.step.genInfo("Fetch and print all collections in the database")
        collections = db.list_collection_names()

        # self.step.genInfo("Collections in '{db_name}': {collections}")
        self.step.genInfo("Collections in  %s :%s " % (db_name, collections))

        self.step.genInfo("switch to my collection")
        collection_name = "signatureStatsHistory"  # Replace with your collection name
        collection = db[collection_name]

        self.step.genInfo("Fetch all documents")
        new_doc = collection.find()
        for item in new_doc:
            self.step.genInfo(item)

        get_full_db_dict = collection.find_one()
        # collection.find_one
        rename_fam = "".join(sign_fam.split("."))
        if get_full_db_dict:
            get_fam_specific_dict = get_full_db_dict.get(rename_fam, {})
            self.step.genInfo(
                "Check if in %s family, %s signature is already present in the database" % (sign_fam, sign_ver))
            if sign_ver not in get_fam_specific_dict:
                get_fam_specific_dict[sign_ver] = str(sign_val)
                # Update the get_full_db_dict with the modified "5.x"
                collection.update_one(
                    {"_id": get_full_db_dict["_id"]},  # Match by _id
                    {"$set": {rename_fam: get_fam_specific_dict}}  # Replace entire "5.x"
                )
                self.step.genInfo("Updated %s  successfully to mongo db!" % sign_ver)
            else:
                self.step.genInfo("Key %s already exists. No update needed." % sign_ver)

            self.step.genInfo("\nFinding out total rules delta for past 7 signature versions\n")
            # Sort these last 7 entries by  latest signature version in descending order
            sorted_last_7_versions = sorted(get_fam_specific_dict.items(), key=lambda x: int(x[0]), reverse=True)[:7]

            # Get the latest signature ver and  value entry
            latest_signature_ver, latest_signature_value = sorted_last_7_versions[0]
            latest_signature_value = int(latest_signature_value)

            # Compute and print the differences from the highest value
            table_data = []
            float_tab_data = []
            for key, value in sorted_last_7_versions[1:]:
                value = int(value)
                diff = latest_signature_value - value
                percentage_diff = (diff / latest_signature_value) * 100
                table_data.append(
                    [latest_signature_ver, latest_signature_value, key, value, diff, f"{percentage_diff:.2f}%"])
                float_tab_data.append(
                    [latest_signature_ver, int(latest_signature_value), key, int(value), float(diff), float(percentage_diff)])

            headers = ["Latest Signature Version", "Latest Total Rules", "Old Signature Version", "Old Total Rules",
                       "Delta in Total Rules ", "Delta in %"]
            self.step.genInfo("\n\n" + tabulate(table_data, headers=headers, tablefmt="pretty") + "\n\n")

            signature_delta_descr_1 = "\nTotal Rules Delta Stats for last 7 Signature Versions:\n\n\t\t" + tabulate(
                table_data, headers=headers, tablefmt="jira")
            self.update_results_to_jira_description(signature_delta_descr_1, jira_input=self.portal_jira_id)

            result_treshold = any(row[-1] <= -10 for row in float_tab_data)
            if result_treshold:
                self.step.genInfo("\nSignature Rules has 10% reduction in last 7 versions, sending a mail notification\n")
                # self.push_mail_notification("5.x", "10888", table_data)
                self.push_mail_notification(sign_fam, sign_ver, tabulate(table_data, headers=headers, tablefmt="pretty"))
        else:
            self.step.genInfo("document not found ")

        self.step.genInfo("close connection to mongodb server")
        client.close()

    def push_mail_notification(self, sign_fam, sign_ver,rules_delta_stats):
        SUBJECT = "ProofPoint Rules Breached 10% Tolerance | Family - %s & Version - %s" % (sign_fam, sign_ver)
        TEXT = 'Hi Team\n'
        TEXT = TEXT + "ProofPoint Rules has breached 10% Tolerance. \n\n Please refer to reduction  in Number of Rules for Family - %s & Version %s in below table:" % (sign_fam, sign_ver)
        TEXT = TEXT + "\n\n" + rules_delta_stats
        TEXT = TEXT + "\n\nThis is a auto-generated mail"
        TEXT = TEXT + "\n\nRegards,\n SQA Automation Team "

        SERVER = "smtp.example.com"
        FROM = "noreply@example.com"
        # FROM = "noreply@example.com"
        TO = os.getenv("MAIL_TO").split(",") # must be a list

        # Send the mail
        # message = f"Subject: {subject}\nFrom: {FROM}\nTo: {TO}\n\n{body}"

        message = """Subject: %s\nFrom: %s\nTo: %s\n\n%s""" % (SUBJECT, FROM, ", ".join(TO), TEXT)

        server = smtplib.SMTP(SERVER)
        server.sendmail(FROM, TO, message)
        server.quit()

    def reset_force_init_on_mongo(self,set_force_init_value=False,db_collection_name=None):

        print("Connecting to mongodb server")
        client = MongoClient("mongodb://localhost:27017/")  # Change if your MongoDB is on a different host
        # Select the database
        print("Swithcing to my db :- idsips")
        db_name = "idsips"  # Replace with your database name
        db = client[db_name]

        print("Fetch and print all collections in the database")
        collections = db.list_collection_names()

        # print("Collections in '{db_name}': {collections}")
        print("Collections in  %s :%s " % (db_name, collections))

        print("switch to my collection")
        collection_name = db_collection_name # Replace with your collection name
        collection = db[collection_name]

        print("Fetch all documents")
        documents = collection.find()

        new_doc = collection.find()
        for item in new_doc:
            print(item)

        print("\n\nset Force init variable to False\n\n")
        # Update using $setField works with only mongo version 5.0.4 above pls note, ubuntu  has 4.0 and slave node has 8.0
        update_query = [
            {
                "$set": {
                    "automation.sqaParams": {
                        "$setField": {
                            # "field": "5.x",
                            "field": "forceInit",
                            "input": "$automation.sqaParams",
                            "value": set_force_init_value
                        }
                    }
                }
            }
        ]

        # Find and update the document without using _id
        collection.update_one({"automation.version": item['automation']['version']}, update_query)
        time.sleep(5)

        print("\n\nset SQA_UPGRADE_GMS variable to False\n\n")
        update_query_2 = [
            {
                "$set": {
                    "automation.sqaParams": {
                        "$setField": {
                            # "field": "5.x",
                            "field": "sqa_upgrade_gms",
                            "input": "$automation.sqaParams",
                            "value": set_force_init_value
                        }
                    }
                }
            }
        ]

        # Find and update the document without using _id
        collection.update_one({"automation.version": item['automation']['version']}, update_query_2)
        time.sleep(5)

        print("\n\nset SQA_UPGRADE_ECOS variable to False\n\n")
        update_query_3 = [
            {
                "$set": {
                    "automation.sqaParams": {
                        "$setField": {
                            # "field": "5.x",
                            "field": "sqa_upgrade_ecos",
                            "input": "$automation.sqaParams",
                            "value": set_force_init_value
                        }
                    }
                }
            }
        ]

        # Find and update the document without using _id
        collection.update_one({"automation.version": item['automation']['version']}, update_query_3)
        time.sleep(5)

        print("Update successful!")
        print("Fetch all documents after update")
        documents = collection.find()

        print("display collections after updating")  # Print each document
        for doc in documents:
            print(doc)

        print("close connection to mongodb server")
        client.close()


    def get_ids_ips_rules_7x(self, profile="Default", filter="", signatureAction="All", classtype="All", severity="All",
                          affected_products="All", rule_category="All", sign_family="7.x"):
        """
        ids/signatures/rules?profile=Default&filter=&signatureAction=all&classtype=All&severity=All&affected_products=All&rule_category=All
        """
        if sign_family == "7.x" and not profile.endswith("_S7"):
            profile = profile + "_S7"
        self.step.genStep("Fetch rules for profile: %s, filter: %s, signatureAction: %s, "
                          "classtype: %s, severity: %s, affected_products: %s, rule_category: %s"
                          % (
                              profile, filter, signatureAction, classtype, severity, affected_products, rule_category))
        if type(filter) == str:
            filter = filter.replace(' ', '%20')
        url = GmsRestURL.IDS_IPS_RULES % (
            profile, filter, signatureAction, classtype, severity, affected_products, rule_category)
        # IDS_IPS_RULES = "ids/signatures/rules?profile=%s&filter=%s&signatureAction=%s&classtype=%s&severity=%s&affected_products=%s&rule_category=%s" % (profile, Filter, signatureAction, classtype, severity, affected_products, rule_category)
        #url="ids/signatures/rules?profile=Default_S5&signature_family=5.x&filter=&signatureAction=all&classtype=All&severity=All&affected_products=All&rule_category=All"
        if self.gms_beyond_signature_family:
            url = f"{url}&signature_family=7.x"
        for attempt in range(5):
            try:
                self.step.genInfo("7x rules| Attempt %d: Fetching rules from URL: %s" % (attempt + 1, url))
                rules = getGmsRestSession(url)
                break
            except Exception as e:
                if attempt < 4:
                    self.step.genWarning("7x rules | Attempt %d failed: %s" % (attempt + 1, e))
                    time.sleep(2)  # Optional: wait before retrying
                else:
                    self.step.genInfo("7x rules | Failed to fetch rules after 5 attempts.")
                    raise e
        # rules = getGmsRestSession(url)
        logging.info(f"Total rules present in profile {profile}: {len(rules)}")
        return rules


    def check_signature_on_portal_eng(self):
        self.step.genInfo(
            "\n\n############################### Check input Signature on  PORTAL ENG  is active or not  ####################################################\n\n")
        self.step.genStep("Get API keys required to access and download signature from portal eng \n")
        # self.idps_api_key = self.get_ids_ips_api_key()
        self.idps_api_key = os.environ.get("PORTAL_ENG_TOKEN")
        self.step.genStep("Get all signatures present in portal eng for a family \n")
        get_all_signatures_in_portal = getPortalRestSession(PortalRestURL.IDPS_SIGNATURE_ID)

        self.step.genStep("Get ID of signature to be downloaded from portal eng for a family \n")
        for signature in get_all_signatures_in_portal:
            if str(signature['version']) == self.upstream_version and signature['suricata'] == self.upstream_family and \
                    signature['level'] == 'strict' and \
                    signature['type'] == 'ips' and signature['status'] == 'active':
                self.step.genInfo(" id is %s" % signature['_id'])
                self.signature_info = copy.deepcopy(
                    signature)  # assert for file not found fail if not found and update result matrix
                self.step.genInfo(" signature_info is %s" % self.signature_info)
        try:
            assert_true(len(self.signature_info) != 0,
                        "Expected Signature %s is either not found on portal or not active" % self.upstream_version)
            self.flag_list['check_signature_version_on_portal'] = "Pass"
            self.step.genInfo("Signature %s is found on portal and active" % self.upstream_version)
        except AssertionError as e:
            self.step.genInfo("Expected Signature %s is either not found on portal or not active" % self.upstream_version)
            self.flag_list['check_signature_version_on_portal'] = "Fail"
            sys.exit(1)

    def verify_signature_on_appliance(self):
        self.step.genInfo(
            "\n\n############################### VERIFY SIGNATURE VERSION ####################################################\n\n")

        self.step.genStep(
            "Get signature version on  appliance from the file /etc/suricata/ecorg_signature_version\n")
        suricata_signature_version = self.check_suricata_signature_version([self.sp1['name']])
        if suricata_signature_version != self.upstream_version:
            self.start_time_in_epoch = self.get_curr_time_epoch()
            self.step.genInfo(
                "Start time in UTC is %s and in epoch is %s\n" % (self.start_time_utc, self.start_time_in_epoch))
            time.sleep(10)
            self.step.genStep("\n\n############## Update IDS/IPS Signatures on GMS from Portal #########\n\n")
            resp = getGmsRestSession(GmsRestURL.IDS_IPS_UPDATE_SIGNATURES)
            time.sleep(2)
            self.step.genInfo("Update IDS/IPS Signatures on GMS restapi response: %s" % resp)
            # assert_true(resp['message'], "Update IDS/IPS Signatures on GMS restapi failed")
            self.step.genInfo("Waiting for %s iteration of  %s seconds  each for signature update to complete on appliance ...\n" %(self.polling_iterations , self.big_wait_seconds))
            # wait_seconds = 120
            for  i in range(int(self.polling_iterations)):
                for remaining in range(int(self.big_wait_seconds), 0, -5):
                    print(f"POLLING for Signature update on appliance ... Iterations- {i+1} == {remaining} seconds remaining")
                    time.sleep(5)
                print(f"Done POLLING | iteration- {i+1}.")
                self.step.genInfo("check signature update is  complete on appliance or not...\n")
                updated_suricata_signature_version = self.check_suricata_signature_version([self.sp1['name']])
                if updated_suricata_signature_version == self.upstream_version:
                    self.step.genInfo(
                        "Signature version is updated on appliance, expected %s and found %s" %
                        (self.upstream_version, updated_suricata_signature_version))
                    break
                else:
                    self.step.genInfo(
                        "Signature version is not updated on appliance, expected %s and found %s" %
                        (self.upstream_version, updated_suricata_signature_version))
            try:
                assert_equal(self.upstream_version, updated_suricata_signature_version, "Signature version is not updated")
                self.flag_list['check_signature_version_on_appliance'] = "Pass"
            except AssertionError as e:
                self.step.genInfo("Signature version is not updated")
                self.flag_list['check_signature_version_on_appliance'] = "Fail"
                sys.exit(1)

            self.check_and_regenerate_suricata_log_entries(self.sp1['name'])
        elif suricata_signature_version == self.upstream_version:
            self.flag_list['check_signature_version_on_appliance'] = "Pass"
            self.step.genStep(
                "\nSend SIGUSR2 so the log file has fresh log entries ... This is done to fetch logs which are lost due to log rotation\n")
            self.start_time_in_epoch = self.get_curr_time_epoch()
            self.step.genInfo(
                "Start time in UTC is %s and in epoch is %s\n" % (self.start_time_utc, self.start_time_in_epoch))
            time.sleep(10)
            spsession = self.spsession[self.sp1['name']]
            cmd = "pm process ids send-signal SIGUSR2"
            spsession.execute(cmd)
            time.sleep(60)
            self.check_and_regenerate_suricata_log_entries(self.sp1['name'])

    def download_signature_from_portal_eng(self):
        self.step.genInfo(
            "\n\n############################### DOWNLOAD SINGATURE FROM PORTAL ENG ####################################################\n\n")

        self.file_name = [self.signature_info['s3Metadata']['Key'],
                          self.signature_info['s3Metadata']['Key'].split(".gz")[0],
                          self.signature_info['s3Metadata']['Key'].split("x-")[1].split(".gz")[0]]
        self.step.genInfo(" file names for script usage are %s \n" % self.file_name)

        self.step.genStep("Download signature from portal eng for a family \n")
        self.step.genInfo(" cwd is %s \n" % os.getcwd())

        curl_cmd = "curl -H \"x-auth-token:%s\" -H \"Content-Type: application/json\" %s --output %s" \
                   % (self.idps_api_key , PORTAL_BASE_URL + PortalRestURL.IDPS_SIGNATURE_DOWNLOAD % self.signature_info['_id'],
                      self.file_name[0])
        self.step.genInfo(curl_cmd)
        result = os.system(curl_cmd)

        self.step.genStep("Move the downloaded signature .gz to .tar file \n")
        self.step.genInfo("mv %s %s.tar \n" % (self.file_name[0], self.file_name[1]))
        os.system(
            "mv %s %s.tar" % (self.file_name[0], self.file_name[1]))

        self.step.genStep("Extract signature .tar file and change to directory \n")
        self.step.genInfo("tar -xvf %s.tar \n" % self.file_name[1])
        os.system("tar -xvf %s.tar" % self.file_name[1])

        self.step.genStep("Change to directory after extraction \n")
        self.step.genInfo("cd tmp/%s \n" % self.file_name[1])
        os.system("cd tmp/%s" % self.file_name[1])

        self.step.genStep("List files and make sure .csv and .rules files are present \n")
        self.step.genInfo("ls -lrt tmp/%s \n" % self.file_name[1])
        os.system("ls -lrt tmp/%s" % self.file_name[1])

    def setup_initial_idps_configs(self):
        self.step.genInfo("\nStart of init cause either of gms_upgrade_flag[%s]  or ecos_upgrade_flag[%s] or force_init[%s] is TRUE\n"
                          %(self.gms_upgrade_flag,self.ecos_upgrade_flag,self.force_init))

        self.assign_adv_sec_license(sps=[self.sp1['name']], license_type="adv_sec_standard")
        self.apply_ids_ips(sps=[self.sp1['name']], mode='ips_inline')
        self.verify_ids_ips_state(sps=[self.sp1['name']], mode='ips_inline')
        self.check_ids_ips_eligibility(sps=[self.sp1['name']])
        self.check_suricata_engine_version(sps=[self.sp1['name']])
        self.add_pcap_security_policy()
        self.add_pcap_routes_on_appliance()

        time.sleep(20)
        self.update_deployment_profile(sp=self.sp1, all_update=False, label_update=True, interfaces=["wan0"],
                                       labels=["INET1"])
        self.update_deployment_profile(sp=self.sp2, all_update=False, label_update=True, interfaces=["wan0"],
                                       labels=["INET1"])
        self.createBIO()
        self.applyBIO()
        self.step.genStep("Verify expected number of tunnels are created \n")
        self.verifyTunnelsUpCount(self.allspsessions[0], max_tun=1, loops=30, interval=10,
                                  passthroughinclude=False)

        self.step.genStep("\nEnd of init , resetting force_init field\n")
        self.reset_force_init_on_mongo(db_collection_name=os.getenv("DB_COLLECTION_FAMILY"))

    def add_pcap_security_policy(self):
        self.sec_data = {
            "data": {
                "map1": {
                    "0_0": {
                        "prio": {
                            "10": {
                                "match": {
                                    "acl": "",
                                    "either_port": "80"
                                },
                                "misc": {
                                    "rule": "enable",
                                    "logging": "disable",
                                    "logging_priority": 0
                                },
                                "comment": "",
                                "gms_marked": False,
                                "set": {
                                    "action": "inspect"
                                }
                            },
                            "20": {
                                "match": {
                                    "protocol": "tcp",
                                    "acl": "",
                                    "either_port": "27031"
                                },
                                "misc": {
                                    "rule": "enable",
                                    "logging": "disable",
                                    "logging_priority": 0
                                },
                                "comment": "",
                                "gms_marked": False,
                                "set": {
                                    "action": "inspect"
                                }
                            },
                            "30": {
                                "match": {
                                    "either_port": "53"
                                },
                                "misc": {
                                    "rule": "enable",
                                    "logging": "disable",
                                    "logging_priority": 0
                                },
                                "comment": "",
                                "gms_marked": False,
                                "set": {
                                    "action": "inspect"
                                }
                            },
                            "40": {
                                "match": {
                                  "either_port": "23"
                                },
                                "misc": {
                                    "rule": "enable",
                                    "logging": "disable",
                                    "logging_priority": 0
                                },
                                "comment": "",
                                "gms_marked": False,
                                "set": {
                                    "action": "inspect"
                                }
                            },
                            "50": {
                                "match": {
                                    "either_port": "2323"
                                },
                                "misc": {
                                    "rule": "enable",
                                    "logging": "disable",
                                    "logging_priority": 0
                                },
                                "comment": "",
                                "gms_marked": False,
                                "set": {
                                    "action": "inspect"
                                }
                            },
                            "65535": {
                                "match": {
                                    "acl": ""
                                },
                                "misc": {
                                    "rule": "enable",
                                    "logging": "disable",
                                    "logging_priority": 0
                                },
                                "comment": "",
                                "gms_marked": False,
                                "set": {
                                    "action": "allow"
                                }
                            }
                        }
                    }
                }
            }
        }
        self.configureSecurityPolicies(secmaps=self.sec_data, sps=self.sp1)

    def add_pcap_routes_on_appliance(self):
        for pcap_ip in self.pcap_src_ips:
            self.create_static_route(self.sp1, subnet=pcap_ip, interface="lan0",
                                     nhop=self.tb_params['TG1_DPIP'])
        for pcap_ip_sp2 in self.pcap_dst_ips:
            self.create_static_route(self.sp2, subnet=pcap_ip_sp2, interface="lan0",
                                     nhop=self.tb_params['TG2_DPIP'])

    def fetch_all_rules_across_all_sources(self):
        self.step.genInfo(
            "\n\n############################### FETCH NUMBER OF RULES - TOTAL,DROP,ALERT ####################################################\n\n")

        self.step.genInfo(" This section  will do the following :\n"
                          "1.Get drop ,alert and total rules from --> .csv filen\n"
                          "2.Get drop ,alert and total rules from --> .rules file\n"
                          "3.Get drop ,alert and total rules from -->  GMS  (restapi)\n"
                          "4.Get drop ,alert and total rules from -->  Appliance (sp.rules and ipsChangeSidAction)\n\n")

        self.step.genInfo("\n\n################## READ rules from Downloaded CSV file #####################\n\n")

        self.step.genStep("Open signature .csv file , read and fetch data\n")
        self.step.genInfo(" cwd is %s \n" % os.getcwd())
        self.res = self.read_csv_file(os.getcwd() + "/tmp/" + self.file_name[1] + "/" + self.file_name[2] + ".csv")
        self.csv_data = self.extract_csv_keys_and_actions(self.res)

        self.drop_csv = 0
        self.inspect_csv = 0
        for val in self.csv_data.values():
            if val == "drop":
                self.drop_csv += 1
            elif val == "alert":
                self.inspect_csv += 1
        self.step.genInfo("Total drop rules from .csv is %s \n" % self.drop_csv)
        self.step.genInfo("Total inspect rules from .csv is %s \n" % self.inspect_csv)
        self.step.genInfo("Total rules from .csv is %s \n" % len(self.csv_data))

        self.step.genInfo("\n\n################## READ rules from Downloaded .rules file #####################\n\n")

        self.step.genStep("Open signature .rules file , read and fetch data \n")
        self.rules_data = self.read_rules_file(
            os.getcwd() + "/tmp/" + self.file_name[1] + "/" + self.file_name[2] + ".rules")
        self.drop_rules_f = self.rules_data[0]
        self.inspect_rules_f = self.rules_data[1]
        self.total_rules_f = self.rules_data[2]
        self.step.genInfo("Total drop rules from .rules is %s \n" % self.drop_rules_f)
        self.step.genInfo("Total inspect rules from .rules is %s \n" % self.inspect_rules_f)
        self.step.genInfo("Total rules from .rules is %s \n" % self.total_rules_f)

        self.step.genInfo("\n\n################## READ rules from GMS #####################\n\n")

        self.step.genStep("Get total drop and inspect count from active signature on gms \n")
        if "7.x" in self.upstream_family or "8.x" in self.upstream_family:
            self.total_rules_on_gms = self.get_ids_ips_rules_7x()
        elif "5.x" in self.upstream_family:
            self.total_rules_on_gms = self.get_ids_ips_rules()
        self.drop_gms = 0
        self.inspect_gms = 0
        for rule in self.total_rules_on_gms:
            if rule['action'] == "drop":
                self.drop_gms += 1
            elif rule['action'] == "alert":
                self.inspect_gms += 1

        self.step.genInfo("Total drop rules from GMS is %s \n" % self.drop_gms)
        self.step.genInfo("Total inspect rules from GMS is %s \n" % self.inspect_gms)
        self.step.genInfo("Total rules from GMS is %s \n" % len(self.total_rules_on_gms))

        self.step.genInfo("\n\n################## READ rules from Appliance #####################\n\n")

        self.step.genStep("Get total drop rules on appliance from the file /var/opt/tms/idsips/ipsChangeSidAction\n")
        self.drop_rules_app = self.ids_ips_drop_rules_app_Sid_Action([self.sp1['name']])

        self.step.genStep("Get total rules on appliance from the file /etc/suricata/rules/sp.rules\n")
        self.all_rules_app = self.ids_ips_all_rules_app_sp_rules([self.sp1['name']])
        self.alert_rules_app = int(self.all_rules_app) - int(self.drop_rules_app)

    def display_all_rules_across_all_sources(self):
        self.step.genInfo(
            "\n\n\n############################### DISPLAY ALL RULES ####################################################\n\n\n")

        headers = ["Rule Type", "Appliance", "GMS", "Rule File", "CSV File"]

        values = [
            ["DROP RULES", self.drop_rules_app, self.drop_gms, self.drop_rules_f, self.drop_csv],
            ["INSPECT RULES", self.alert_rules_app, self.inspect_gms, self.inspect_rules_f, self.inspect_csv],
            ["TOTAL RULES", self.all_rules_app, str(len(self.total_rules_on_gms)), self.total_rules_f,
             str(len(self.csv_data))]
        ]
        self.step.genInfo("\n\n" + tabulate(values, headers=headers, tablefmt="pretty") + "\n\n")
        new_descr_1 = "\nRules Stats\n\n\t\t" + tabulate(values, headers=headers, tablefmt="jira")
        self.update_results_to_jira_description(new_descr_1, jira_input=self.portal_jira_id)

    def verify_all_rules_across_all_sources(self):
        self.step.genInfo(
            "\n\n############################### VERIFY ALL RULES ####################################################\n\n")

        self.step.genInfo(
            "check if all rules are same in all the files i.e -->>  Appliance == GMS == .csv == .rules \n\n")
        try:
            assert_true(int(self.drop_rules_app) == self.drop_gms == int(self.drop_rules_f) == self.drop_csv,
                        "ERROR in DROP RULES : Appliance %s | GMS %s | rule_file %s | csv_file %s" %
                        (int(self.drop_rules_app), self.drop_gms, int(self.drop_rules_f), self.drop_csv))
            self.flag_list['equal_drop_rules_count'] = "Pass"
        except AssertionError:
            self.step.genWarning(
                "AssertionError: Appliance %s | GMS %s | rule_file %s | csv_file %s" %
                (int(self.drop_rules_app), self.drop_gms, int(self.drop_rules_f), self.drop_csv))
            self.step.genInfo("Drop rules count mismatch, please check the logs")
            self.flag_list['equal_drop_rules_count'] = "Fail"

        try:
            assert_true(self.alert_rules_app == self.inspect_gms == int(self.inspect_rules_f) == self.inspect_csv,
                        "ERROR in INSPECT RULES :  Appliance %s | GMS %s | rule_file %s |csv_file %s" %
                        (self.alert_rules_app, self.inspect_gms, int(self.inspect_rules_f), self.inspect_csv))
            self.flag_list['equal_alert_rules_count'] = "Pass"
        except AssertionError:
            self.step.genWarning(
                "AssertionError: Appliance %s | GMS %s | rule_file %s | csv_file %s" %
                (self.alert_rules_app, self.inspect_gms, int(self.inspect_rules_f), self.inspect_csv))
            self.step.genInfo("Inspect rules count mismatch, please check the logs")
            self.flag_list['equal_alert_rules_count'] = "Fail"
        try:
            assert_true(int(self.all_rules_app) == len(self.total_rules_on_gms) == self.total_rules_f == len(self.csv_data),
                        "ERROR in TOTAL RULES : Appliance %s | GMS %s | rule_file %s | csv_file %s" %
                        (int(self.all_rules_app), len(self.total_rules_on_gms), self.total_rules_f, len(self.csv_data)))
            self.flag_list['equal_total_rules_count'] = "Pass"
        except AssertionError:
            self.step.genWarning(
                "AssertionError: Appliance %s | GMS %s | rule_file %s | csv_file %s" %
                (int(self.all_rules_app), len(self.total_rules_on_gms), self.total_rules_f, len(self.csv_data)))
            self.step.genInfo("Total rules count mismatch, please check the logs")
            self.flag_list['equal_total_rules_count'] = "Fail"

        self.step.genInfo("\n\n\t ######################## Run time set flags are ###################  \n\n\t %s" % self.flag_list)

    def verify_suricata_logs_for_errors_and_warnings(self):
        self.step.genInfo(
            "\n\n############################### VERIFY suricata.log for Errors  ####################################################\n\n")

        pattern1 = "1 rule files processed. " + str(len(self.csv_data)) + " rules successfully loaded, 0 rules failed"
        pattern2 = ['Error', 'Warning', 'ERROR', 'WARNING']

        try:
            self.check_suricata_log_file(self.sp1['name'], expected_pattern=pattern1)
            self.flag_list['rule_processed_suricata_log'] = "Pass"
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
            self.step.genInfo("Suricata log file has no %s pattern" % pattern1)
            self.flag_list['rule_processed_suricata_log'] = "Fail"

        for log_str in pattern2:
            try:
                self.check_suricata_log_file(self.sp1['name'], expected_pattern=log_str, pattern_present=False)
                self.flag_list['check_for_no_'+log_str+'_log_on_suricata'] = "Pass"
            except Exception as e:
                self.step.genWarning("Exception: %s" % e)
                self.step.genInfo("Suricata log file has no %s pattern" % log_str)
                self.flag_list['check_for_no_'+log_str+'_log_on_suricata'] = "Fail"


        self.step.genInfo("\n\n\t ######################## Run time set flags are ###################  \n\n\t %s" % self.flag_list)


    def verify_pcap_traffic_flows_and_idps_events(self):
        self.step.genInfo(
            "\n\n############################### VERIFY TRAFFIC ####################################################\n\n")
        headers = ["Rule ID", "Application", "Action", "Mode", "Src VRF", "Src Zone", "Dst VRF", "Dst Zone"]
        # new_descr = "\nTraffic pcap replay Stats:\n\n\t\t" + tabulate([], headers=headers, tablefmt="jira")
        new_descr = "\nIDPS Event Stats on pcap replay:\n\n\t\t" + tabulate([], headers=headers, tablefmt="jira")
        self.update_results_to_jira_description(new_descr, jira_input=self.portal_jira_id)

        self.step.genInfo("Send traffic using tcpreplay on machine %s \n" % self.tgs[0]['name'])

        for appl, rule_number, rule_msg, \
                src_ip, dst_ip, dst_domain, \
                src_port, dst_port, e_msg, \
                e_proto in \
                zip(self.flow_application, self.rule_id, self.rule_msg_pattern,
                    self.flow_src_ip, self.flow_dst_ip, self.flow_dst_domain,
                    self.flow_src_port, self.flow_dst_port, self.event_msg,
                    self.event_protocol):
            self.spsession[self.sp1['name']].execute('active-flows reset-all')
            self.step.genInfo("\nSending Traffic with below parameters\n"
                              "\t\t application : %s\n"
                              "\t\t rule_number : %s\n"
                              "\t\t rule_msg : %s\n"
                              "\t\t src_ip : %s\n"
                              "\t\t dst_ip : %s\n"
                              "\t\t dst_domain : %s\n"
                              "\t\t src_port : %s\n"
                              "\t\t dst_port : %s\n"
                              "\t\t e_msg : %s\n"
                              "\t\t e_proto : %s\n" % (
                                  appl, rule_number, rule_msg, src_ip, dst_ip, dst_domain, src_port, dst_port, e_msg,
                                  e_proto)
                              )
            time.sleep(40)
            result = self.playtcpreplay(rule=rule_number, intf=self.tb_params['TG1_DP_IF'])
            time.sleep(50)

            # if dst_domain is None:
            #     dst_domain = None

            self.step.genInfo("Setting expected flow details as below : ")
            exp_rule_number = rule_number
            exp_rule_msg = rule_msg
            self.step.genInfo("\n\t  exp_rule_number : %s \n\t exp_rule_msg %s" % (exp_rule_number, exp_rule_msg))

            # if ('7' in self.upstream_family or '8' in self.upstream_family) and rule_number == self.rule_id[2]:
            if ('7' in self.upstream_family or '8' in self.upstream_family) and rule_number == self.exclusive_7x_rules[0]:
                self.step.genInfo("Changing expected rule_number from %s to %s \n and rule msg details from %s to %s"
                                  % (rule_number, self.substitute_7x_rule[0], rule_msg, self.substitute_7x_rule[1]))
                self.step.genInfo("This is done to avoid rule_id mismatch in the flow details ")
                exp_rule_number = self.substitute_7x_rule[0]
                exp_rule_msg = self.substitute_7x_rule[1]
                self.step.genInfo(
                    "\n\t New exp_rule_number : %s \n\t New exp_rule_msg %s" % (exp_rule_number, exp_rule_msg))

            expected_flow_details = [
                {'section': 'General',
                 'sub_section': 'Security',
                 'flow_field': 'IPS Mode',
                 'value': "Strict"
                 },
                {'section': 'General',
                 'sub_section': 'Security',
                 'flow_field': 'Action',
                 'value': "Deny - IPS Drop"
                 },
                {'section': 'General',
                 'sub_section': 'Security',
                 'flow_field': 'IPS Drop Reason',
                 'value': exp_rule_number + ":" + exp_rule_msg
                 }
            ]

            self.step.genInfo(
                "\n\t Original expected flow  fields details  : %s \n\t " % expected_flow_details)

            try:
                # if '5' in self.upstream_family and rule_number == self.rule_id[0]:
                # if rule_number == self.rule_id[0]:
                if rule_number == self.exclusive_5x_rules[0]:

                    self.traffic_flow_5x_http1_result1 = self.verifyFlowDetail(src_ip=src_ip, dst_ip=dst_ip,
                                                                               dst_domain=dst_domain,
                                                                               port=dst_port, sp=self.sp1,
                                                                               multiple_details=True,
                                                                               expected_flow_details=expected_flow_details)
                    if not self.traffic_flow_5x_http1_result1:
                        self.step.genInfo(
                            "Changing expected rule_number from %s to %s \n and rule msg details from %s to %s"
                            % (rule_number, self.sub_rule_id_info_5x_http_1[0], rule_msg,
                               self.sub_rule_id_info_5x_http_1[1]))

                        self.step.genInfo("This is done to avoid rule_id mismatch in the flow details ")

                        expected_flow_details[2]['value'] = self.sub_rule_id_info_5x_http_1[0] + ":" + \
                                                            self.sub_rule_id_info_5x_http_1[1]

                        self.step.genInfo(
                            "\n\t New modified expected flow  fields details  : %s \n\t " % expected_flow_details)

                        self.traffic_flow_5x_http1_result2 = self.verifyFlowDetail(src_ip=src_ip, dst_ip=dst_ip,
                                                                                   dst_domain=dst_domain,
                                                                                   port=dst_port, sp=self.sp1,
                                                                                   multiple_details=True,
                                                                                   expected_flow_details=expected_flow_details)
                        assert_true(self.traffic_flow_5x_http1_result2,
                                    f"Flow not found for neither of the expected rule ids {rule_number} and {self.sub_rule_id_info_5x_http_1[0]}")

                else:
                    assert_true(self.verifyFlowDetail(src_ip=src_ip, dst_ip=dst_ip, dst_domain=dst_domain,
                                                      port=dst_port, sp=self.sp1, multiple_details=True,
                                                      expected_flow_details=expected_flow_details))

                self.flag_list['traffic_for_rule_id_' + rule_number] = "Pass"

                # if ('7' in self.upstream_family or '8' in self.upstream_family) and rule_number == self.rule_id[2]:
                if ('7' in self.upstream_family or '8' in self.upstream_family) and rule_number == self.exclusive_7x_rules[0]:
                    self.traffic_status[rule_number] = [rule_number, "Strict", "Deny - IPS Drop",
                                                        self.substitute_7x_rule[0] + ":" + self.substitute_7x_rule[1]]
                # elif '5' in self.upstream_family and rule_number == self.rule_id[0]:
                elif '5' in self.upstream_family and rule_number ==  self.exclusive_5x_rules[0]:
                    if self.traffic_flow_5x_http1_result1:
                        self.traffic_status[rule_number] = [rule_number, "Strict", "Deny - IPS Drop",
                                                            rule_number + ":" + rule_msg]
                    else:
                        self.traffic_status[rule_number] = [rule_number, "Strict", "Deny - IPS Drop",
                                                            self.sub_rule_id_info_5x_http_1[0] + ":" +
                                                            self.sub_rule_id_info_5x_http_1[1]]
                else:
                    self.traffic_status[rule_number] = [rule_number, "Strict", "Deny - IPS Drop",
                                                        rule_number + ":" + rule_msg]

            except AssertionError:
                self.step.genWarning("AssertionError: Flow details do not match")
                self.step.genInfo("Flow details do not match, please check the logs")
                self.flag_list['traffic_for_rule_id_' + rule_number] = "Fail"
                self.traffic_status[rule_number] = [rule_number, "Not Found", "Not Found", "Not Found"]

            self.step.genInfo(
                "\n\n\t ######################## Run time set flags are ###################  \n\n %s" % self.flag_list)

            self.step.genInfo(
                "\n\n############################### VERIFY IDPS EVENT LOG  ####################################################\n\n")

            self.step.genInfo(
                "Verify that IDPS event is generated for the traffic  on the gms page for appliance DUT\n")
            time.sleep(30)
            self.event_msg_content = "[Drop] " + e_msg + " " + self.ecos_info + " {" + e_proto + "} " \
                                     + src_ip + ":" + src_port + " -> " + dst_ip + ":" + dst_port

            self.events_idps = self.get_events_sp(self.sp1['name'])
            self.expected_idps_event = []
            for events in self.events_idps:
                if rule_number in events['ruleid']:
                    self.expected_idps_event.append(events)
            self.step.genInfo("DEBUG : items in Expected IDPS events list are %s" % self.expected_idps_event)
            try:
                assert_true(len(self.expected_idps_event) > 0,
                            "Event Error 1: no event alerts were generated for %s " % rule_number)

                if self.beyond9600:
                    datetime = self.expected_idps_event[0]['datetime'].split("T")[0] + " " + \
                               self.expected_idps_event[0]['datetime'].split("T")[1].split(".")[0]
                else:
                    datetime = self.expected_idps_event[0]['datetime']

                event_time_in_epoch = int(subprocess.check_output(
                    "date -d '" + datetime + " " + self.app_time_zone + "' +%s ",
                    shell=True).decode().strip())

                assert_true(event_time_in_epoch > self.start_time_in_epoch,
                            "Event Error 2: event log is very old and not latest event for %s " % rule_number)
                assert_true(rule_number in self.expected_idps_event[0]['ruleid'],
                            "Event Error 3: event log msg doesnt match rule id %s " % rule_number)
                assert_true(self.event_msg_content in self.expected_idps_event[0]['message'],
                            "Event Error 4: event log msg doesnt contain expected strings for  %s " % rule_number)
                self.flag_list['idps_event_rule_id_' + rule_number] = "Pass"
                idps_event_text = self.expected_idps_event[0]['message']
            except AssertionError:
                self.step.genWarning("AssertionError: No event alerts were generated for %s " % rule_number)
                self.step.genInfo("No event alerts were generated for %s " % rule_number)
                self.flag_list['idps_event_rule_id_' + rule_number] = "Fail"
                idps_event_text = None

            if len(self.expected_idps_event) < 1:
                idps_event_text = None
            # else:
            #     idps_event_text = self.expected_idps_event[0]['message']
            traffic_result_description = self.create_new_description(idps_event_text,
                                                                     application=appl, rule_id=rule_number)
            self.update_results_to_jira_description(traffic_result_description, jira_input=self.portal_jira_id)

    def display_pcap_traffic_flows_and_idps_events(self):
        self.step.genInfo("\n\n############################### DISPLAY TRAFFIC FLOW TABLE ####################################################\n\n")
        traffic_hdr = ["Rule ID", "IPS mode", "Action","Reason"]
        traffic_rows = list(self.traffic_status.values())
        traffic_table = tabulate(traffic_rows, headers=traffic_hdr, tablefmt="pretty")
        self.step.genInfo("\nTraffic table is :\n\n %s\n" % traffic_table)
        traffic_descr = "\nTraffic Flow Details on pcap replay:\n\n\t\t" + tabulate(traffic_rows, headers=traffic_hdr, tablefmt="jira")
        self.update_results_to_jira_description(traffic_descr, jira_input=self.portal_jira_id)

    def display_idps_signature_sanity_result_matrix(self):
        self.step.genStep("\n\n########################### DISPLAY Result Matrix ###############################################################\n\n")
        # Convert dictionary to a list of tuples for tabulation
        flag_headers = ['SI','Tests for Signature : '+self.upstream_version+' & Family : '+self.upstream_family, 'Result']
        # flag_rows = [(key, value) for key, value in self.flag_list.items()]
        flag_rows = [(i + 1, key, value) for i, (key, value) in enumerate(self.flag_list.items())]

        # Tabulate the data
        flag_table = tabulate(flag_rows, headers=flag_headers, tablefmt="pretty")
        self.step.genInfo("\n %s\n" % flag_table)