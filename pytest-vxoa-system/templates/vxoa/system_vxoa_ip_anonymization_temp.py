import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp
from api.common.tShark import *
from urllib.error import HTTPError
import copy
import re
import time


class SystemVxoaIPAnonymizationTemp(SystemVxoaTemp):
    """
    IP Anonymization feature library for verifying firewall logs/IDS Events/Flow export.
    Author:Jkumar
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.step.genStep("Started Initial setup")
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(
            sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.src_tg_name = self.drive_data['tgs_name'][0]
        self.dst_tg_name = self.drive_data['tgs_name'][1]
        self.src_tg_eth1_ip = self.drive_data['tg_eth1_ip'][0]
        self.dst_tg_eth1_ip = self.drive_data['tg_eth1_ip'][1]
        self.tgs = createSpecificTgInfos([self.src_tg_name,self.dst_tg_name], 'full')
        self.remote_rec_1=self.tgs[0]['mgmt_addr']
        self.src_tg_sess = self.tgs[0]['tgsess']
        # self.tgs_session=createSpecificTgInfos(tgs_name, 'full')
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.flow_ips=[self.tb_params['tga1'],self.tb_params['tgb1']]
        self.ports=['8001','9001']
        self.allspsessions = []
        self.spsession = {}
        self.gmsrest = GmsRest()
        self.sps = ApMgmGlobals.getallAppliance()
        self.ids_sps_name=[self.sps[1]['name']]
        #this keep changging as new profile updates from portal
        self.url1=("dig @" + lab_credentials.get('ip_0385') + " backupitapp.com")
        self.url="curl -A 'DownloadForcer' www.google.com"
        for sp in self.sps:
            app_sess = ApplianceSession(sp)
            self.allspsessions.append(app_sess)
            self.spsession[sp['name']] = app_sess
        self.netpk1 = self.gmsrest.getAppliancesNepk(self.sps[0]['name'])
        self.netpk2 = self.gmsrest.getAppliancesNepk(self.sps[1]['name'])
        self.iptoint = lambda x: sum(
            [256 ** j * int(i) for j, i in enumerate(x.split('.')[::-1])])
        self.biodetail = {'name': 'Catchall', 'wanPorts': {"primary": [1], "backup": []}, 'boostTraffic': True,
                          'zoneId': 0, 'overlayFallbackOption': '1',
                          'internetPolicy': {"policyList": ["local_breakout"],
                                             "localBreakout": {"primary": ["2"], "backup": []}}, 'match': {
                "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.tsharkobj = tshark(self.tgs[0]['tgsess'])
        self.gms_signature_family_from = "9.3.1"
        self.gms_ips_inline_from = "9.4.1"
        self.vxoa_signature_family_from = (lab_credentials.get('ip_0423'))
        self.vxoa_ecos_info_from = (lab_credentials.get('ip_0430'))
        self.gms_beyond_signature_family = compareVersion(getGmsRestSession(GmsRestURL.GMSSERVER_BRIEFINFO)['release'],
                                                          self.gms_signature_family_from)
        self.step.genInfo("Completed Initial setup")


    def udp_traffic_to_ip(
            self,
            src_tgs_name=None,
            src_tg_ip=None,
            dst_ip=None):
        if (src_tg_ip is None) or (dst_ip is None):
            self.step.genStep("Provide Source TG IP and dst_ip ")
        else:
            tgs_name = [src_tgs_name]
            tgs = createSpecificTgInfos(tgs_name, 'full')
            self.traffic_src_sess = tgs[0]['tgsess']
            self.step.genInfo(
                "Send UDP traffic, src: %s, dst: %s." %
                (src_tg_ip,dst_ip))
            self.traffic_src_sess.execute("nohup iperf -c %s -u &" % (dst_ip))

    def generate_ids_traffic(
            self,
            src_tgs_name=None,
            src_tg_ip=None,
            cmd=None):
        if (src_tg_ip is None) or (cmd is None):
            self.step.genStep("Provide Source TG IP and dst ")
        else:
            tgs_name = [src_tgs_name]
            tgs = createSpecificTgInfos(tgs_name, 'full')
            self.traffic_src_sess = tgs[0]['tgsess']
            self.step.genInfo(
                "Send IDS traffic, src: %s cmd:%s," %
                (src_tg_ip,cmd))
            self.traffic_src_sess.execute(cmd)
            time.sleep(30)

    def verify_logsettings(self, mask=24, sp=None):
        if sp==None:
            sp=self.sps[0]
        out = applianceGetBySp(RestURL.LOGGING_CONFIG, sp)
        assert_true(True==out['mask_enable'] and out['mask_ipv4']==mask)

    def config_logsettings_and_remotereceivers(self,remote_rec,protocol="UDP",mask=24,log_level="Notice",sp=None,fac="local2"):
        if sp==None:
            sp=self.sps[0]
        self.step.genInfo("configuring IP Anonymization with mask:%s"% mask)
        log_config={
            "logsettings":{
            "min_priority": log_level,
            "threshold_size": 52428800,
            "keep_number": 30,
            "auditlog": "local0",
            "flow": "local2",
            "system": "local1",
            "ids": "local3",
            "logStatefulWanDrops": False,
            "mask_enable": True,
            "mask_ipv4": mask,
            "format_log_enable": True
            },
            "remotereceivers": [
            {
                "ip": remote_rec,
                "self": {
                    "fac": fac,
                    "port": 514,
                    "protocol": protocol,
                    "sslCert": None,
                    "sslCertState": None,
                    "verifyServerCertificate": False,
                    "min_severity": log_level
                    }
                }
            ]
            }
        appliancePostBySp(RestURL.LOGGING,log_config,sp)

    def remove_logsettings_and_remotereceivers(self,mask=24,sp=None):
        if sp==None:
            sp=self.sps[0]
        self.step.genInfo("removing IP Anonymization with and settings to mask:%s" % mask)
        log_config={
            "logsettings":{
            "min_priority": "Notice",
            "threshold_size": 52428800,
            "keep_number": 30,
            "auditlog": "local0",
            "flow": "local2",
            "system": "local1",
            "ids": "local3",
            "logStatefulWanDrops": False,
            "mask_enable": False,
            "mask_ipv4": mask,
            "format_log_enable": False
            },
            "remotereceivers": []
            }
        appliancePostBySp(RestURL.LOGGING,log_config,sp)
    def config_remotereceivers(self,remote_rec,protocol="UDP",log_level="Notice",sp=None,fac="local2"):
        if sp == None:
            sp = self.sps[0]
        self.step.genInfo("configuring rem rec")
        log_config =  [
                {
                    "ip": remote_rec,
                    "self": {
                        "fac": fac,
                        "port": 514,
                        "protocol": protocol,
                        "sslCert": None,
                        "sslCertState": None,
                        "verifyServerCertificate": False,
                        "min_severity": log_level
                    }
                }
            ]
        appliancePostBySp(RestURL.LOGGING_REMOTE, log_config, sp)

    def configureSecpol(self,secmaps=None,logging_priority="6",sp=None,ip=(lab_credentials.get('ip_0385')),action="deny"):
        if sp == None:
            sp = self.sps[0]
        self.step.genInfo("configure sec pol to %s from %s" % (action,ip))
        if secmaps == None:
            secmaps = {
            "data": {
              "map1": {
                "0_0": {
                  "prio": {
                    "10": {
                      "comment": "",
                      "gms_marked": False,
                      "match": {
                        "acl": "",
                        "either_ip": ip+"/32"
                      },
                      "misc": {
                        "rule": "enable",
                        "logging_priority": logging_priority,
                        "logging": "enable"
                      },
                      "set": {
                        "action": action
                      }
                    },
                    "65535": {
                      "comment": "",
                      "gms_marked": False,
                      "match": {
                        "acl": ""
                      },
                      "misc": {
                        "rule": "enable",
                        "logging": "disable",
                        "logging_priority": "0"
                      },
                      "set": {
                        "action": "allow"
                      }
                    }
                  }
                }
              }
            }
        }
        appliancePostBySp(RestURL.SECURITY_MAPS, secmaps, sp)

    def removeSecpolrule(self,secmaps=None,sp=None):
        if sp==None:
            sp=self.sps[0]
        self.step.genInfo("remove sec pol")
        applianceRestDeleteBySp("securityMaps/map1/0_0/10", sp)

    def clearLogs(self,tg=''):
        self.step.genInfo("Clear log file")
        if tg == '':
            tg = self.tgs[0]['tgsess']
        #self.clear_buffer(self.tgs[0]['tgsess'])
        tg.execute("> /var/log/messages")
        self.allspsessions[0].execute("logging files rotation force")
        self.clear_buffer(self.allspsessions[1])
        self.allspsessions[1].execute("logging files rotation force")

    def abortTraffic_and_clearlogs(self, only_source=False):
        """
        Abort all traffic
        """
        self.step.genStep("Aborting traffic and logs")
        self.traffic_src_sess.execute("> /var/log/messages")
        self.traffic_src_sess.execute("> /etc/out.txt")
        if only_source:
            self.traffic_src_sess.execute("kill -9 `ps -ef | grep -e ping -e iperf | grep -v color | awk '{print $2}'`")
        else:
            list(map(lambda x: x.execute("kill -9 `ps -ef | grep -e ping -e iperf | grep -v color | awk '{print $2}'`"),
                [self.traffic_src_sess, self.traffic_dst_sess]))
        self.step.genInfo("Traffic aborted")

    def verify_ip_masking_in_log(self, session=None, sp=None, log_enable=True, masked_ips=None,level="Notice",suricata=False):
        self.step.genInfo("verifying IP Anonymization on tg")
        self.clear_buffer(session)
        # self.clearLogs()
        time.sleep(5)
        if sp == None:
            sp = self.sps[0]
        if suricata == True:
            tg_cli_execute = ["> /etc/out.txt","cat /var/log/messages | grep 'srcAddr' | grep 'dstAddr' | grep %s | grep 'suricata' >> /etc/out.txt" % sp['name'], "cat /etc/out.txt"]
        else:
            tg_cli_execute = ["> /etc/out.txt",
                              "cat /var/log/messages | grep 'srcAddr' | grep 'dstAddr' | grep %s | grep %s >> /etc/out.txt" % (
                              sp['name'], level.upper()), "cat /etc/out.txt"]

        for cli_cmd in tg_cli_execute:
            self.clear_buffer(session)
            logger.info(cli_cmd)
            out = session.execute(cli_cmd)
        ecv_logs = out
        logger.info(ecv_logs)

        if log_enable:
            self.step.genInfo("Verify log file that it has logs from %s" % sp['name'])
            assert_true(masked_ips[0] in ecv_logs and masked_ips[1] in ecv_logs and sp['name'] in ecv_logs)
            self.step.genInfo("Logs from %s is present in remote server log" % masked_ips)
        else:
            self.step.genInfo("Verify log file that it has no logs from %s" % masked_ips)
            assert_false(ecv_logs)
            self.step.genInfo("Logs from %s is not present in remote server log as expected" % masked_ips)

    def verfiy_ip_anonymization_status_on_cli(self,mask=24,status="Enabled",sess=None):
        if sess==None:
            sess=self.allspsessions[0]
        out = sess.execute("show logging")
        assert_true("IP Anonymization: %s" % status in out and "Mask Length: %s" % str(mask))

    def config_ip_anonymization_from_cli(self,mask=24,status="enable",sess=None,level='notice'):
        if sess==None:
            sess=self.allspsessions[0]
        sess.execute("logging local %s" % level)
        sess.execute("logging privacy-mask %s" % status)
        sess.execute("logging privacy-mask ipv4 prefix %s" % mask)

    def deleteSecurityPolicy_vrf(self, policy=None, src_zone="Default", dst_zone="Default", src_segment="Default",
                                 dst_segment="Default", action="allow", acl="", priority='20000', logging="disable",
                                 logging_priority="0", rule='enable'):
        self.step.genStep("Deleting Security policy rule from vrf %s zone %s to vrf %s zone %s" % (
        src_segment, src_zone, dst_segment, dst_zone))
        if policy is None:
            src_zone_id = self.get_zone_id_vrf(segment_name=src_segment, zone_name=src_zone)
            dst_zone_id = self.get_zone_id_vrf(segment_name=dst_segment, zone_name=dst_zone)
            from_to = str(src_zone_id) + "_" + str(dst_zone_id)
            policy_data = {
                "data": {
                    "map1": {
                        from_to: {
                            "prio": {
                                "65535": {
                                    "match": {},
                                    "misc": {'rule': 'enable', 'logging': 'disable', 'logging_priority': 0},
                                    "comment": "",
                                    "gms_marked": True,
                                    "set": {'action': 'allow'}
                                }
                            }
                        }
                    }
                },
                "settings": {"map1": {"logging": {"imp_fw_drop": "2"}}},
                "options": {"merge": False, "templateApply": False}
            }
        else:
            if policy.lower() == 'default':
                policy_data = {"data": {"map1": {}}, "settings": {"map1": {"logging": {"imp_fw_drop": 2}}},
                               "options": {"merge": False, "templateApply": False}}
            else:
                policy_data = policy
        src_seg_id = self.get_segment_id(segment=src_segment)
        dst_seg_id = self.get_segment_id(segment=dst_segment)
        map = str(src_seg_id) + "_" + str(dst_seg_id)
        tail_url = GmsRestURL.VRF_SECURITY_POLICY_MAP % map
        postGmsRestSession(tail_url, policy_data)
        time.sleep(60)  # waiting for security policy setting to get push to all appliances from orchestrator
        self.step.genInfo("Security policy rule deleted from vrf %s zone %s to vrf %s zone %s" % (
        src_segment, src_zone, dst_segment, dst_zone))

    def config_flowExport(self,ipaddr=None,collector_type="ipfix-udp",sp=None,mask=24,enable=True,lan_rx=False,
                          lan_tx=False,wan_rx=False,wan_tx=False):
        if sp == None:
            sp = self.sps[1]
        netF1 = {
            "active_timeout": 1,
            "collector_type1": collector_type,
            "collector_type2": "ipfix-udp",
            "if_wan_tx": True,
            "enable": enable,
            "ipaddr1": ipaddr,
            "if_lan_rx": True if lan_rx else False,
            "if_wan_tx": True if wan_tx else False,
            "ipaddr2": ("0.0.0.0"),
            "if_lan_tx": True if lan_tx else False,
            "if_wan_rx": True if wan_rx else False,
            "ipfix_tmplt_rfrsh_t": 1,
            "port1": 2055,
            "port2": 2055,
            "mask_enable": True,
            "mask_ipv4": mask,
            "optional_ies": {"app_perf_ies": False, "zbf_ies": False}
        }
        appliancePostBySp(RestURL.NETFLOW, netF1, sp)

    def remove_flow_export(self,sp=None):
        if sp == None:
            sp = self.sps[1]
        netF1={
              "active_timeout": 1,
              "collector_type1": "netflow5",
              "collector_type2": "netflow5",
              "enable": False,
              "if_lan_rx": False,
              "if_lan_tx": False,
              "if_wan_rx": False,
              "if_wan_tx": True,
              "ipaddr1": ("0.0.0.0"),
              "ipaddr2": ("0.0.0.0"),
              "ipfix_tmplt_rfrsh_t": 10,
              "mask_enable": False,
              "mask_ipv4": 24,
              "optional_ies": {
                "app_perf_ies": False,
                "zbf_ies": False
              },
              "port1": 2055,
              "port2": 2055
            }
        appliancePostBySp(RestURL.NETFLOW, netF1, sp)

    def scpfile_from_tg(self,filename , path, tgs=None):
        if tgs == None:
            tgs = self.tgs[0]
        command = "scp -r "  + tgs['login'] + "@" + tgs['mgmt_addr'] + ":" + path + " " + filename
        child = pexpect.spawn(command,timeout=180)
        self.step.genInfo('cmd %s' %(command))
        i = child.expect(['assword:', r"yes/no"], timeout=60)
        if i == 0:
            child.sendline(self.tgs[1]['password'])
        elif i == 1:
            child.sendline("yes")
            child.expect("assword:", timeout=60)
            child.sendline(self.tgs[1]['password'])
        data = child.read()
        child.close()

    def verify_ip_masking_in_exported_flows(self, session=None, masked_ips=None,jsonfile=None):
        self.step.genInfo("verifying IP Anonymization on tg")
        self.clear_buffer(session)
        # self.clearLogs()
        time.sleep(5)

        out_1 = session.execute("cat %s | grep cflow.srcaddr" % jsonfile)
        logger.info(out_1)
        out_2 = session.execute("cat %s | grep cflow.dstaddr" % jsonfile)
        logger.info(out_2)


        self.step.genInfo("Verify flow exported and masking")
        assert_true(masked_ips[0] in out_1,"Not found masking on flow exported ")
        assert_true(masked_ips[1] in out_2, "Not found masking on flow exported ")

    def config_ip_anonymization_from_cli_flow_export(self, mask=24, status="enable", sess=None,rec=None,
                                                     collector='ipfix-udp',traffic='wan_tx'):
        if sess == None:
            sess = self.allspsessions[0]
        sess.execute("flow-export enable")
        sess.execute("flow-export destination 1 %s 2055 collector-type %s" % (rec,collector))
        sess.execute("flow-export traffic-type %s" % traffic)
        sess.execute("flow-export privacy-mask %s" % status)
        sess.execute("flow-export privacy-mask ipv4 prefix-length %s" % mask)

    def config_flow_export_netflow_gms(self,remote_rec=None,lan_rx=False,mask=24,
                          lan_tx=False,wan_rx=False,wan_tx=False,collector_type1='ipfix-udp'):
        url = "appliance/rest?nePk=%s&url=netFlow" % self.netpk2
        data={
              "enable": True,
              "active_timeout": "1",
              "ipfix_tmplt_rfrsh_t": "10",
               "if_lan_rx": True if lan_rx else False,
            "if_wan_tx": True if wan_tx else False,
            "if_lan_tx": True if lan_tx else False,
            "if_wan_rx": True if wan_rx else False,
              "optional_ies": {
                "app_perf_ies": False,
                "zbf_ies": False
              },
              "mask_enable": True,
              "mask_ipv4": mask,
              "ipaddr1": remote_rec,
              "port1": "2055",
              "collector_type1": collector_type1
            }
        postGmsRestSession(url,data)








