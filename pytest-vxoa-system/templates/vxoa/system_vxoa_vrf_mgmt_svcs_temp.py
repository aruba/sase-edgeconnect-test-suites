import time

from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
import re
import json
from datetime import date, timedelta
import requests
import lab_credentials

class SystemVrfMgmtSvcsTemp(SystemVxoaVRFTemp, FlowsHelpers):
    """
    VRF template for management services testcases
    author: rbaranwal
    """
    def init(self):
        pass

    def setUp(self):
        self.vrf_init()
        self.sps = ApMgmGlobals.getallAppliance()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.BIO1 = self.drive_data["BIO"][0]
        self.eth0_gateway = self.drive_data["eth0_gateway"][0]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.appliance = self.sp1
        self.appliance_username=self.sp1['login']
        self.appliance_password = self.sp1['password']
        self.spa_lan0 = self.tb_para['ecva_lan0_ip']
        self.spb_wan0 = self.tb_para['ecva_wan0_ip']
        self.spb_lan0 = self.tb_para['ecva_lan0_ip']
        self.spb_lan1 = self.tb_para['ecva_lan1_ip']
        self.spb_lan2 = self.tb_para['ecva_lan2_ip']
        self.local_tg1 = self.drive_data["local_tgs"][0]
        self.local_tg2 = self.drive_data["local_tgs"][1]
        self.local_tg3 = self.drive_data["local_tgs"][2]
        self.remote_tg1 = self.drive_data["remote_tgs"][0]
        self.remote_tg2 = self.drive_data["remote_tgs"][1]
        self.remote_tg3 = self.drive_data["remote_tgs"][2]
        self.expected_tx_action = self.drive_data["tx_action"]
        self.tunnel = self.drive_data["tunnel"]
        self.local_tg1_dpip = self.tb_para['ddaneswari-tga-eth1']
        self.local_tg2_dpip = self.tb_para['ddaneswari-tga2-eth1']
        self.local_tg3_dpip = self.tb_para['ddaneswari-tga3-eth1']
        self.remote_tg1_dpip = self.tb_para['ddaneswari-tgb-eth1']
        self.remote_tg2_dpip = self.tb_para['ddaneswari-tgb2-eth1']
        self.wanem_datapath_ip = self.tb_para['wanem_eth1_ip']
        self.tx_action = ""
        self.loopbacklabelid="13"
        self.loopbacklabelname="loopbacklabel"
        self.process_ipaddr = ''
        self.process_port = ''
        self.snmpv3user = 'admin123'
        self.snmpv3password = lab_credentials.get('snmp_password')
        # SP default login and password
        self.default_login = self.sp1['login']
        self.default_password = self.sp1['password']
        # SP RADIUS/TACACS+ server login and password
        self.radius_login = self.drive_data["radius_user"][0]
        self.radius_passwd = self.drive_data["radius_passwd"][0]
        self.tacacs_login = self.drive_data["tacacs_user"][0]
        self.tacacs_passwd = self.drive_data["tacacs_passwd"][0]
        self.postAuthenticationByGmsRest = False
        self.server_auth_types = ['radius', 'tacacs']
        # server_configuration must be a dict, and the format must be: {'radius': [{},{},{}],'tacacs': [{},{},{}]}
        self.server_configuration = {
            "radius":
                [
                    {"host": self.local_tg1_dpip, "auth_port": 1812, "key": lab_credentials.get('lab_password'), "timeout": 3,
                     "retransmit": 1}
                ],
            "tacacs":
                [
                    {"host": "%s" % self.local_tg1_dpip, "auth_port": 49, "auth_type": 'pap', "key": lab_credentials.get('lab_password'),
                     "timeout": 3, "retransmit": 1}
                ]
        }
        self.init()  # Testcase specific init will override this
        self.beyond9600 = compareApplianceVersion(self.spsession[self.sp1['name']], (lab_credentials.get('ip_0444')))
        self.msg = "Ecorg Systems"
        if self.beyond9600:
            self.msg = "HPE Aruba Networking"
        self.step.genInfo("Completed Initial setup")

    def showMgmtIp(self, sp):
        self.step.genInfo("show mgmt ip")
        return self.spsession[sp].execute("show ip mgmt-ip")

    def configureMgmtIp(self, sp, mgmt_ip=None, config=True):
        if config:
            assert_false(mgmt_ip is None, "Provide mgmt ip")
            self.step.genInfo("Configure mgmt ip")
            return self.spsession[sp].execute("ip mgmt-ip %s" % mgmt_ip)
        else:
            self.step.genInfo("Remove mgmt ip")
            self.spsession[sp].execute("no ip mgmt-ip")

    def updateMGMTServices(self, applianceName, add_label=False, **kwargs):
        ###
        # updateMGMTServices(applianceName, sshd="lan0", node="mgmt0")
        ###
        self.step.genStep('Configure source interface for management services.')
        mgmt_config = self.getMgmtServices(applianceName)
        nepk = self.getApplianceID(applianceName)
        network_interfaces = self.getNetworkInterfaces(applianceName)
        for service, srcinterface in list(kwargs.items()):
            if service in ["netflowd", "node", "ntpd", "snmpd", "sshd", "syslogd", "aaa", "dhcrelay"]:
                if not (srcinterface in network_interfaces or srcinterface == 'any'): # check if srcinterface is a label
                    srcinterface = self.get_interface_from_label(applianceName, label=srcinterface)
                    assert_true(srcinterface, "No interfaces could be mapped to label")
                mgmt_config[service].update({"srcinf": srcinterface})
            else:
                assert_false(True, "management service not identified" )
        self.step.genInfo(mgmt_config)
        postGmsRestSession(GmsRestURL.MGMT_SERVICES % nepk, mgmt_config)
        time.sleep(10)

    def getNetworkInterfaces(self, applianceName):
        """
        Get Network Interfaces
        """
        network_interfaces = []
        nepk = self.getApplianceID(applianceName)
        results = getGmsRestSession(GmsRestURL.APPLIANCE_NETWORK_INTERFACES % nepk)
        for key in results['ifInfo']:
            network_interfaces.append(key['ifname'])
        return network_interfaces

    def getMgmtServices(self, applianceName):
        """
        Get Mgmt Services
        """
        nepk = self.getApplianceID(applianceName)
        results = getGmsRestSession(GmsRestURL.MGMT_SERVICES % nepk)
        return results

    def verify_appliancelogin_from_tg(self, tgsession, applianceIP, username=None, password=None, timeout=20, verify_flow=True):
        """
            Verify appliance login on given interface ip address from tgs
        """
        if username is None:
            username = self.appliance_username
        if password is None:
            password = self.appliance_password

        etx = '\x03'  # <Ctrl+C>
        self.step.genInfo('sshpass -p %s ssh -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no %s@%s'
                          % (password, username, applianceIP))
        tgsession.execute('sshpass -p %s ssh -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no %s@%s'
                       % (password, username, applianceIP), timeout=timeout)
        time.sleep(5)
        ret = tgsession.execute('en', timeout=timeout)
        self.step.genInfo("CLI: %s" % ret)
        if ' #' in ret:
            self.step.genInfo("Logged in, return True")
            if verify_flow:
                expected_flow_details = [{
                    'section': 'General',
                    'sub_section': 'Route',
                    'flow_field': 'Tx Action',
                    'value': self.tx_action
                }]
                if 'datapath_ip' in tgsession.session:
                    assert_true(self.verifyFlowDetail(src_ip=tgsession.session['datapath_ip'], dst_ip=applianceIP, sp=self.sp1, port=22,
                                                      multiple_details=True, expected_flow_details=expected_flow_details))
                else:
                    assert_true(
                        self.verifyFlowDetail(src_ip=self.wanem_datapath_ip, dst_ip=applianceIP, sp=self.sp1,
                                              port=22,
                                              multiple_details=True, expected_flow_details=expected_flow_details))

            res = tgsession.execute('exit', timeout=10)
            return True

        res = tgsession.execute(etx, timeout=10)  # <Ctrl+C> to make sure quit password prompt
        time.sleep(1)
        self.step.genInfo(res)
        return False

    def add_loopback(self, sps=None, interface=None, ip=None, mask=None, label=None, zone="Default", vrf=None):
        self.step.genStep("Adding Loopback interface for all SPs")
        label_id = ''
        vrf_id = 0
        zone_id = ''
        if not sps:
            sps = self.sps
        if not (interface and ip and mask):
            assert False, "Mandatory parameters missing while adding loopback interface"
        if label:
            interfacelabels = self.get_interfacelabels(sps[0]['name'])
            for key in interfacelabels:
                for iter in interfacelabels[key]:
                    if interfacelabels[key][iter] == label:
                        label_id = iter
                        break
                if label_id:
                    break
        if zone:
            all_zones = applianceGetBySp(RestURL.ALL_ZONES, sps[0])
            for key, zone_data in list(all_zones.items()):
                if zone == zone_data["name"]:
                    zone_id = key
                    break

        if vrf:
            all_vrfs = applianceGetBySp(RestURL.VRF_SEGMENTS, sps[0])
            for key, vrf_data in list(all_vrfs.items()):
                if vrf == vrf_data["name"]:
                    vrf_id = key
                    break
            vrf_zone_map = getGmsRestSession(GmsRestURL.VRF_ZONES_MAP)
            for segment_id, zone_data in list(vrf_zone_map.items()):
                if segment_id == str(vrf_id):
                    zones = list(zone_data.values())
                    for z in zones:
                        if z['name'] == zone:
                            zone_id = z['id']
                            break
            loopback_data = {interface: {"admin": 'true', "ipaddr": ip, "nmask": mask,
                                         "label": label_id, "zone": zone_id, "vrf_id": vrf_id}}
        else:
            loopback_data = {interface: {"admin": 'true', "ipaddr": ip, "nmask": mask, "label": label_id}}
        list(map(lambda x: appliancePostBySp(RestURL.LOOPBACK, loopback_data, x), sps))
        self.step.genStep("Added Loopback interface for all SPs")

    def get_interfacelabels(self, applianceName):
        """
            Get Interface Labels
        """
        nepk = self.getApplianceID(applianceName)
        results = getGmsRestSession(GmsRestURL.APPLIANCE_REST_INTERFACELABELS % nepk)
        return results

    def add_interfacelabel(self, labelname=None, labelid=None, lan_label=True):
        if not labelname:
            labelname = self.loopbacklabelname
        if not labelid:
            labelid = self.loopbacklabelid
        self.org_labels = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS)
        labeldata = {labelid: {"name": labelname, "active": True, "topology": 0}}
        data = self.org_labels
        if lan_label:
            data['lan'].update(labeldata)
        else:
            data['wan'].update(labeldata)
        self.step.genInfo(data)
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, data)
        time.sleep(90)

    def get_interface_from_label(self, applianceName, label=None):
        if label == None:
            return
        label_map = self.get_interfacelabels(applianceName)
        for key in label_map:
            for iter in label_map[key]:
                if label_map[key][iter] == label:
                    return "%s/%s" % (key, iter)
        return

    def rebootAppliance(self, sp):
        self.step.genStep("Reboot appliance")
        self.spsession[sp].execute('wr m')
        time.sleep(10)
        self.spsession[sp].execute('reboot')
        time.sleep(5)
        self.step.genStep("Waiting for appliances to reboot")
        session.waitForAppliancesToReboot([self.spsession[sp]])
        self.step.genStep("Wait 45 seconds to reboot ")
        time.sleep(45)
        self.step.genStep("Regain appliance session")
        self.spsession[sp].close()
        self.allspsessions = []
        self.spsession = {}
        self.sps = ApMgmGlobals.getallAppliance()
        for sp in self.sps:
            app_sess = ApplianceSession(sp)
            self.allspsessions.append(app_sess)
            self.spsession[sp['name']] = app_sess
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]

    def remove_loopback(self, sps=None, interface=None):
        self.step.genStep('Deleting Configured loopback ip')
        list(map(lambda x: applianceRestDeleteBySp(RestURL.LOOPBACK+"/%s" % interface, x), sps))

    def configureMultipleNetflowCollector(self, sp, nfcollector_ips, nfcollector_port='2055'):
        self.step.genInfo("Configure multiple netflow collectors on Appliance")
        netflow_conf = {
            "enable": True,
            "active_timeout": "1",
            "ipfix_tmplt_rfrsh_t": "10",
            "if_wan_tx": True,
            "if_wan_rx": True,
            "if_lan_tx": True,
            "if_lan_rx": True,
            "optional_ies": {
                "app_perf_ies": False,
                "zbf_ies": False
            },
            "ipaddr1": nfcollector_ips[0],
            "port1": nfcollector_port,
            "ipaddr2": nfcollector_ips[1],
            "port2": nfcollector_port,
            "collector_type1": "netflow5"
        }
        appliancePostBySp(RestURL.NETFLOW, netflow_conf, sp)

    def configureNetflowCollector(self, sp, nfcollector_ip, nfcollector_port='2055', **kwargs):
        wan_tx = kwargs.get("wan_tx", True)
        wan_rx = kwargs.get("wan_rx", True)
        lan_tx = kwargs.get("lan_tx", True)
        lan_rx = kwargs.get("lan_rx", True)
        self.step.genInfo("Configure netflow collector on Appliance")
        netflow_conf = {
            "enable": True,
            "active_timeout": "1",
            "ipfix_tmplt_rfrsh_t": "10",
            "if_wan_tx": wan_tx,
            "if_wan_rx": wan_rx,
            "if_lan_tx": lan_tx,
            "if_lan_rx": lan_rx,
            "optional_ies": {
                "app_perf_ies": False,
                "zbf_ies": False
            },
            "ipaddr1": nfcollector_ip,
            "port1": nfcollector_port,
            "collector_type1": "netflow5"
        }
        appliancePostBySp(RestURL.NETFLOW, netflow_conf, sp)

    def removeNetflowCollector(self, sp):
        self.step.genInfo("Remove netflow collector on Appliance")
        netflow_conf = {
            "enable": False,
            "active_timeout": "1",
            "ipfix_tmplt_rfrsh_t": "10",
            "if_wan_tx": True,
            "if_wan_rx": True,
            "if_lan_tx": True,
            "if_lan_rx": True,
            "optional_ies": {
                "app_perf_ies": False,
                "zbf_ies": False
            }
        }
        appliancePostBySp(RestURL.NETFLOW, netflow_conf, sp)

    def startNetflowCapture(self, tgsess, data_dir="/data/netflow", nfcollector_port="2055"):
        self.step.genInfo("Start netflow capture on server")
        self.kill_netflow(tgsess)
        self.step.genInfo("Create Netflow data directory on server")
        tgsess.execute("mkdir -p %s" % data_dir)
        netflow_capture_cmd = "nfcapd -D -t 60 -l %s -p %s" % (data_dir, nfcollector_port)
        self.step.genStep('Setup netflow collector to listen on port "%s".' % nfcollector_port)
        tgsess.execute(netflow_capture_cmd)

    def dumpNetflowCapture(self, tgsess, data_dir="/data/netflow"):
        self.step.genInfo("Dump netflow capture on server")
        netflow_dump_cmd = "nfdump -R %s" % data_dir
        data = tgsess.execute(netflow_dump_cmd)
        self.step.genInfo(data)
        return data

    def kill_netflow(self, tgsess, data_dir="/data/netflow"):
        self.step.genInfo("Stop netflow capture on server")
        kill_nfcap_cmd = "killall -9 nfcapd"
        tgsess.execute(kill_nfcap_cmd)
        rmdir_cmd = "rm -rf %s" % data_dir
        tgsess.execute(rmdir_cmd)

    def verifyNetflowCapture(self, data):
        self.step.genInfo('Verify Netflow Capture flow contains specific flow')
        data_list = data.split('\r\n')
        exp_src = self.tg_client['datapath_ip']
        exp_dst = "%s:%s" % (self.tg_server['datapath_ip'], self.port[0])
        exp_line = [x for x in data_list if exp_src in x and exp_dst in x]
        self.step.genInfo(exp_line)
        return exp_line

    def verifyNetflowMgmtSvc(self, nfcollector_hostsess, verify_flow=True, sp=None):
        self.step.genInfo("Verify Netflow Mgmt Svcs")
        if not sp:
            sp=self.sps[0]
        result = 0
        self.startNetflowCapture(nfcollector_hostsess)
        sendTrafficsOnPortsByIperf(self.tg_server, self.tg_client, self.port)
        time.sleep(30)
        self.verify_netstat_output(sp, process_name='netflow', ipaddr=self.process_ipaddr, port='', protocol='udp')
        if verify_flow:
            count = 0
            while count < 5:
                self.step.genStep("Flow Fields verification - Iteration %s" % count)
                expected_flow_details = [{
                    'section': 'General',
                    'sub_section': 'Route',
                    'flow_field': 'Tx Action',
                    'value': self.tx_action
                }]
                result = self.verifyFlowDetail(src_ip=self.process_ipaddr, dst_ip=self.nfcollector_ip, sp=self.sp1, port=2055,
                                                  multiple_details=True, expected_flow_details=expected_flow_details)
                if result:
                    break
                time.sleep(30)
                count+=1
            else:
                assert_true(False, "Error: Matching flows was not found in 5 iterations")
        else:
            time.sleep(90)
        netflow_data = self.dumpNetflowCapture(nfcollector_hostsess)
        match = self.verifyNetflowCapture(netflow_data)
        if match:
            result = 1
        abortSendTrafficsByIperf(self.tg_server, self.tg_client)
        self.kill_netflow(nfcollector_hostsess)
        return result

    def verify_netstat_output(self, sp, process_name='', ipaddr='', port='', protocol=''):
        self.step.genStep('Verifying netstat output for process {}'.format(process_name))
        spsession_shell = ApplianceSession(sp)
        applianceCliToShell(spsession_shell)
        resp = spsession_shell.execute('netstat -anvp | grep {}'.format(process_name))
        resp_list = resp.split('\r\n')
        exp_line = [x for x in resp_list if process_name in x and ipaddr in x and port in x and protocol in x]
        self.step.genInfo(exp_line)
        assert_true(exp_line, "netstat verification failed")

    def restartSyslog(self, syslogsess):
        self.step.genStep('Clear log messages on syslog server')
        syslogsess.execute('> /var/log/messages')
        self.step.genInfo("Restart process rsyslog on server host")
        cmd = "service rsyslog restart"
        syslogsess.execute(cmd)

    def configureMultipleSyslog(self, sp, syslog_ips, min_severity='Info', facility='all'):
        self.step.genStep('Configure multiple remote log receiver "%s" on appliance.' % syslog_ips)
        server_data = []
        for syslog_ip in syslog_ips:
            server_data_dict = {'self': {}, 'ip': syslog_ip}
            server_data_dict['self']['fac'] = facility
            server_data_dict['self']['min_severity'] = min_severity
            server_data.append(server_data_dict)
        appliancePostBySp(RestURL.LOGGING_REMOTE, server_data, sp)

    def configureSyslog(self, sp, syslog_ip, min_severity='Info', facility='all'):
        self.step.genStep('Configure remote log receiver "%s" on appliance.' % syslog_ip)
        if syslog_ip is None:
            logger.error("server ip can not be None")
        server_data = []
        server_data_dict = {'self': {}, 'ip': syslog_ip}
        server_data_dict['self']['fac'] = facility
        server_data_dict['self']['min_severity'] = min_severity
        server_data.append(server_data_dict)
        appliancePostBySp(RestURL.LOGGING_REMOTE, server_data, sp)

    def removeSyslog(self, sp, syslog_ip):
        self.step.genStep('Remove remote log receiver "%s" on appliance.' % syslog_ip)
        #server_data = []
        #appliancePostBySp(RestURL.LOGGING_REMOTE, server_data, sp)
        appliancesess = ApplianceSession(sp)
        printCliError(appliancesess.execute("en"))
        printCliError(appliancesess.execute("no logging %s facility %s" % (syslog_ip, 'all')))

    def verifySyslog(self, sp, syslogsess, syslog_ip, verify_flow=True):
        self.step.genInfo("Verifying Mgmt Svcs Syslog with syslog server configured at {}".format(syslog_ip))
        self.restartSyslog(syslogsess)
        self.configureSyslog(sp, syslog_ip)
        time.sleep(20)
        self.step.genStep('Verify log messages are sent to the remote log receiver.')
        messages = syslogsess.execute('cat /var/log/messages')
        result = re.findall('Added new remote logging host', messages)
        #self.step.genInfo('/var/log/messages: %s, result: %s.' % (messages, result))
        if verify_flow:
            expected_flow_details = [{
                'section': 'General',
                'sub_section': 'Route',
                'flow_field': 'Tx Action',
                'value': self.tx_action
            }]
            assert_true(self.verifyFlowDetail(src_ip=self.process_ipaddr, dst_ip=syslog_ip, sp=self.sp1, port=514,
                                              multiple_details=True, expected_flow_details=expected_flow_details))

        self.verify_netstat_output(sp, process_name='syslog', ipaddr=self.process_ipaddr, port=self.process_port, protocol='udp')
        self.removeSyslog(sp, syslog_ip)
        return result

    def enablesnmpv1v2v3(self, sp, community="public", snmpv3user=None, snmpv3password=None):
        self.step.genInfo('Enabling SNMP configurations for versions v1 v2 and v3')
        if not snmpv3user:
            snmpv3user = self.snmpv3user
        if not snmpv3password:
            snmpv3password = self.snmpv3password
        snmp_data = {
            "access": {
                "rocommunity": community
            },
            "listen": {
                "enable": True
            },
            "traps": {
                "trap_community": "public",
                "enable": False
            },
            "auto_launch": True,
            "v3": {
                "users": {
                    snmpv3user: {
                        "hash_type": "sha",
                        "auth_key": snmpv3password,
                        "self": snmpv3user,
                        "privacy_key": "",
                        "enable": True,
                        "privacy_type": "aes-128"
                    }
                }
            },
            "encAuth": True,
            "encPri": False
        }
        appliancePostBySp(RestURL.SNMP, snmp_data, sp)
        self.step.genInfo('Enabled SNMP configurations for SNMP versions v1, v2 and v3')

    def disablesnmpv1v2v3(self, sp):
        self.step.genInfo('Disabling SNMP configurations for SNMP versions v1, v2 and v3')
        snmp_data = {
            "access": {
                "rocommunity": ""
            },
            "listen": {
                "enable": True
            },
            "traps": {
                "trap_community": "public",
                "enable": False
            },
            "auto_launch": False,
            "encAuth": False,
            "encPri": False
        }
        appliancePostBySp(RestURL.SNMP, snmp_data, sp)
        self.step.genInfo('Disabled SNMP configurations for SNMP versions v1, v2 and v3')

    def snmp_v1_get(self, snmphostsess, snmp_ip, community='public'):
        self.step.genInfo('Verifying SNMPGET for v1')
        result = 0
        sResp = snmphostsess.execute(
            "snmpget -v1 -c {} {} SNMPv2-MIB::sysDescr.0".format(community, snmp_ip))
        self.step.genInfo('SNMP v1 get info {}'.format(sResp))
        #if 'Ecorg Systems' in sResp:
        if self.msg in sResp:
            result = 1
            self.step.genInfo('snmpget v1 successful')
        else:
            self.step.genInfo('snmpget v1 Failed')
        return result

    def snmp_v2_get(self, snmphostsess, snmp_ip, community='public'):
        self.step.genInfo('Verifying SNMPGET for v2')
        result = 0
        sResp = snmphostsess.execute(
            "snmpget -v2c -c {} {} SNMPv2-MIB::sysDescr.0".format(community, snmp_ip))
        self.step.genInfo('SNMP v2 get info {}'.format(sResp))
        #if 'Ecorg Systems' in sResp:
        if self.msg in sResp:
            result = 1
            self.step.genInfo('snmpget v2 successful')
        else:
            self.step.genInfo('snmpget v2 Failed')
        return result

    def snmp_v3_get(self, snmphostsess, snmp_ip, snmpv3user=None, snmpv3password=None):
        self.step.genInfo('Verifying SNMPGET for v3')
        if not snmpv3user:
            snmpv3user = self.snmpv3user
        if not snmpv3password:
            snmpv3password = self.snmpv3password
        result = 0
        getCmd = "snmpget -v3 -l authNoPriv -u {} -a SHA -A {} -x AES {} SNMPv2-MIB::sysDescr.0".format(snmpv3user, snmpv3password,snmp_ip)
        self.step.genInfo(getCmd)
        sResp = snmphostsess.execute(getCmd)
        self.step.genInfo('SNMP get info {}'.format(sResp))
        #Linux SEL4-VX1000A <redacted-ip>-rc1 #1 VXOA <redacted-ip>_60045 SMP Mon Jun 6 13:24:57 PDT 2016 x86_64
        #if 'Ecorg Systems' in sResp:
        if self.msg in sResp:
            result = 1
            self.step.genInfo('snmpget v3 successful')
        else:
            self.step.genInfo('snmpget v3 Failed')
        return result

    def verifySnmpMgmtSvc(self,snmphostsess, snmp_ip, sp=None, verify_flow=True):
        self.step.genInfo("Verifying snmp Mgmt Svcs")
        if not sp:
            sp = self.sps[0]
        result = 1
        result = result * self.snmp_v1_get(snmphostsess, snmp_ip)
        if verify_flow:
            expected_flow_details = [{
                'section': 'General',
                'sub_section': 'Route',
                'flow_field': 'Tx Action',
                'value': self.tx_action
            }]
            if 'datapath_ip' in snmphostsess.session:
                assert_true(self.verifyFlowDetail(src_ip=snmphostsess.session['datapath_ip'], dst_ip=snmp_ip, sp=self.sp1, port=161,
                                                  multiple_details=True, expected_flow_details=expected_flow_details))
            else:
                # this is for wanem host
                assert_true(self.verifyFlowDetail(src_ip=self.wanem_datapath_ip, dst_ip=snmp_ip, sp=self.sp1,port=161, multiple_details=True, expected_flow_details=expected_flow_details))
        result = result * self.snmp_v2_get(snmphostsess, snmp_ip)
        result = result * self.snmp_v3_get(snmphostsess, snmp_ip)
        self.verify_netstat_output(sp, process_name='snmp', ipaddr=self.process_ipaddr, port=self.process_port,
                                   protocol='udp')
        return result

    def configureSnmpTrapReceiver(self, sp, snmptrap_ip, community="public"):
        self.step.genInfo("Configuring SNMP trap receiver on appliance")
        snmp_data = {
            "access": {
                "rocommunity": community
            },
            "listen": {
                "enable": True
            },
            "traps": {
                "trap_community": community,
                "enable": True
            },
            "auto_launch": True,
            "v3": {
                "users": {
                    "admin": {
                        "hash_type": "sha",
                        "auth_key": "",
                        "self": "admin",
                        "privacy_key": "",
                        "enable": False,
                        "privacy_type": "aes-128"
                    }
                }
            },
            "encAuth": False,
            "encPri": False,
            "trapsink": {
                "sink": {
                    snmptrap_ip: {
                        "self": snmptrap_ip,
                        "enable": True,
                        "community": "",
                        "type": "trap-v1"
                    }
                }
            }
        }
        appliancePostBySp(RestURL.SNMP, snmp_data, sp)

    def removeSnmpTrapReceiver(self, sp):
        self.step.genInfo('Removing SNMP Trap Receiver from appliance')
        snmp_data = {
            "access": {
                "rocommunity": ""
            },
            "listen": {
                "enable": True
            },
            "traps": {
                "trap_community": "public",
                "enable": False
            },
            "auto_launch": False,
            "encAuth": False,
            "encPri": False
        }
        appliancePostBySp(RestURL.SNMP, snmp_data, sp)

    def kill_snmptrap(self, tgsess, trap_file="/var/trap.log"):
        self.step.genInfo("Kill snmptrapd and remove trap file")
        kill_cmd = "killall -9 snmptrapd"
        tgsess.execute(kill_cmd)
        rm_cmd = "echo >%s" % trap_file
        tgsess.execute(rm_cmd)

    def startSnmpTrapCapture(self, snmprecsess):
        self.step.genInfo("Start SNMP Trap capture on server")
        self.kill_snmptrap(snmprecsess)
        # Start snmptrap receiving
        cmd = "snmptrapd -A -d -n -Lf /var/trap.log"
        self.step.genStep("Setup snmp trap capture")
        snmprecsess.execute(cmd)

    def triggerSnmptrap(self, appliancesess):
        self.step.genInfo("Disabling Tunnel, to generate SNMP Trap")
        tunRemote = getTunnelInfo(appliancesess)['name']
        if compareApplianceVersion(appliancesess, '8.3.0') and '(' in tunRemote:
            tunRemote = re.findall('(.*)\(', tunRemote)[0]
        tunRemote=self.tunnel[0]
        cliRet = appliancesess.execute('interface tunnel {} admin down'.format(tunRemote))
        self.step.genInfo('Sleep 15 seconds to waiting for tunnel down')
        time.sleep(15)
        cliRet = appliancesess.execute('interface tunnel {} admin up'.format(tunRemote))
        self.step.genInfo('Sleep 60 seconds to waiting for tunnel up')
        time.sleep(60)

    def readSnmpTrapgenerated(self, snmprecsess):
        self.step.genInfo("Verify SNMP Trap capture on server")
        cmd = "cat /var/trap.log"
        self.step.genStep("Read captured snmp traps")
        data = snmprecsess.execute(cmd)
        return data

    def verifySnmpTrapMgmtSvc(self, appliance, snmprecsess, verify_flow=True):
        self.step.genInfo("Verify mgmt service SNMP Trap on server")
        self.startSnmpTrapCapture(snmprecsess)
        self.triggerSnmptrap(appliance)
        ret = self.readSnmpTrapgenerated(snmprecsess)
        if verify_flow:
            expected_flow_details = [{
                'section': 'General',
                'sub_section': 'Route',
                'flow_field': 'Tx Action',
                'value': self.tx_action
            }]
            assert_true(self.verifyFlowDetail(src_ip=self.source_ip, dst_ip=self.snmptrap_ip, sp=self.sp1, port=162,
                                              multiple_details=True, expected_flow_details=expected_flow_details))
        if 'Tunnel state is Down' in ret:
            return 1
        return 0

    def configureNTP(self, sp, NTPserver, dateTime="", zone="UTC"):
        self.step.genInfo("Configuring NTP server {}".format(NTPserver))
        date, time = dateTime.split()[0], dateTime.split()[1]
        ntp_config = dict()
        ntp_config['timeTmp'] = {
            "now": {
                    "datetime": dateTime,
                    "date": date,
                    "time": time
                },
            "zone": zone
            }
        if not NTPserver:
            ntp_config["ntp"] = dict()
            ntp_config["ntp"]["enable"] = False
        else:
            ntp_config["ntp"] = {
                "enable": True,
                "server": {
                    "address": {
                        NTPserver: {
                            "prefer": False,
                            "self": NTPserver,
                            "enable": True,
                            "version": "4"
                        }
                    }
                }
            }
        self.step.genInfo(json.dumps(ntp_config))
        appliancePostBySp(RestURL.DATETIME, ntp_config, sp)

    def getNTPdetails(self, sp):
        self.step.genInfo("Fetching configured system Datetime config")
        resp = applianceGetBySp(RestURL.DATETIME, sp)
        datetime = resp['timeTmp']['now']['datetime']
        ntp_server = ''
        if resp['ntp']['enable']:
            ntp_server = list(resp['ntp']['server']['address'].keys())[0]
        zone = resp['timeTmp']['zone']
        return ntp_server, datetime, zone

    def verifyNTPMgmtSvc(self, sp, ntp_server, datetime=None, verify_flow=True):
        self.step.genInfo("Verifying Mgmt Svcs NTP")
        if not datetime:
            yesterday_date = (date.today() - timedelta(days=2)).strftime('%Y/%m/%d')
            datetime = yesterday_date + " " + self.origDatetime.split()[1]
        self.configureNTP(sp, '', datetime)
        # Configure ntp server
        self.configureNTP(sp, ntp_server, datetime)
        time.sleep(10)
        if verify_flow:
            expected_flow_details = [{
                'section': 'General',
                'sub_section': 'Route',
                'flow_field': 'Tx Action',
                'value': self.tx_action
            }]
            assert_true(self.verifyFlowDetail(src_ip=self.process_ipaddr, dst_ip=ntp_server, sp=self.sp1, port=123,
                                              multiple_details=True, expected_flow_details=expected_flow_details))
        self.verify_netstat_output(sp, process_name='ntp', ipaddr=self.process_ipaddr, port=self.process_port,
                                   protocol='udp')
        curr_datetime = self.getNTPdetails(sp)[1]
        if self.origDatetime.split()[0] == curr_datetime.split()[0]:
            self.step.genInfo("Date time successfully synced")
            return 1
        self.step.genInfo("Date time sync not successful")
        return 0

    def restartNTPserver(self, hostsessions):
        self.step.genInfo("Restarting ntp server")
        for hostsess in hostsessions:
            cmd = "systemctl restart ntpd"
            hostsess.execute(cmd)

    def GetFlowDetail(self, netpk=None, src=None, dst=None, protocol=None, port=None, vrf1=None, vrf2=None,
                          dscp="any", zone1=None, zone2=None, nouptime=None, dest_port=None, uptime=None,
                          start_time=None, end_time=None, application=None):
        # get specific flow details with sequence id and flow id
        if uptime and start_time and end_time:
            self.url = "flow/" + netpk + "/q?ip1=" + src + "&&&ip2=" + dst + "&&port2=" + dest_port + "&termStartTime=" + str(
                start_time) + "000&termEndTime=" + str(
                end_time) + "000&ipEitherFlag=true&portEitherFlag=true&&&&&&protocol=tcp&&dscp=any&&&&&&&filter=all&edgeHA=false&builtIn=falsec&uptime=termCustom&&bytes=total&duration=any&&maxFlows=10000&_=1636524414110"
        else:
            self.url = "flow/" + netpk + "/q?ip1=" + src + "&&&ip2=" + dst + "&&port2=" + dest_port + "&ipEitherFlag=true&portEitherFlag=true&&&appliction="+application+"&&&protocol=" + protocol + "&&dscp=any&&&&&&&filter=all&edgeHA=false&builtIn=false&&uptime=term5m&bytes=total&duration=any&"
        logger.info(self.url)
        self.af1 = getGmsRestSession(self.url)
        logger.info(self.af1)
        if len(self.af1["flows"]) >= 1:
            for i in self.af1["flows"]:
                if dst in i:
                    id = i[0]
                    seq = i[1]
                    break
                else:
                    return False
            self.getflowurl = "flow/flowDetails2/" + netpk + "/q?id=" + str(id) + "&seq=" + str(seq)
            self.af2 = getGmsRestSession(self.getflowurl)
            logger.info(self.af2)
            return self.af2
        else:
            logger.info("Flow not found")
            return False

    def verify_netflow_config(self, sp, expected_data):
        """
        Verify the netflow configuration from the GET response.
        """
        self.step.genInfo("GET: netflow config")
        response = applianceGetBySp(RestURL.NETFLOW, sp)
        result = all(response.get(field) == value for field, value in expected_data.items())
        if result:
            self.step.genInfo("Netflow configuration from GET response verified successfully.")
        else:
            assert_true(False, "Error: Verification failed for Netflow config from GET response")

    def changeRadiusServerSecretKey(self, server_session, key=None):
        if key is None:
            key = lab_credentials.get('lab_password')
        res = server_session.execute("cat /etc/raddb/clients.conf | grep 'secret ='")
        self.step.genInfo(res)
        self.step.genStep("sed -i 's/secret =.*/secret = %s/g' /etc/raddb/clients.conf" % key)
        server_session.execute("sed -i 's/secret =.*/secret = %s/g' /etc/raddb/clients.conf" % key)
        response = server_session.execute("cat /etc/raddb/clients.conf | grep 'secret ='")
        self.step.genInfo(response)
        lines = response.splitlines()
        for item in lines:
            assert_true(key in item)

        time.sleep(1)
        server_session.execute("systemctl restart radiusd")

    def changeTacacsServerSecretKey(self, server_session, key=None):
        if key is None:
            key = lab_credentials.get('lab_password')
        self.step.genStep("sed -i 's/key =.*/key = \"%s\"/g' /etc/tac_plus.conf" % key)
        server_session.execute("sed -i 's/key =.*/key = \"%s\"/g' /etc/tac_plus.conf" % key)
        response = server_session.execute("cat /etc/tac_plus.conf | grep 'key ='")
        assert_true(key in response)
        time.sleep(1)
        server_session.execute("service tac_plus restart")
        time.sleep(3)

    def postAuthenticationByRest(self, original_authentication, authentication_json_data, authentication_order, default_group, map_order):
        self.auth_method = {}
        for i, auth_method in enumerate(authentication_order):
            i = i + 1
            if auth_method:
                self.auth_method.update({"%s" % i: {"self": i, "name": "%s" % auth_method}})

        if "default-group" in original_authentication.get('aaa').get('author'):
            self.author = {
                "default-group": "%s" % default_group,
                "map-order": "%s" % map_order
            }
        elif "default-user" in original_authentication.get('aaa').get('author'):
            self.author = {
                "default-user": "%s" % default_group,
                "map-order": "%s" % map_order
            }
        aaa = {
            "auth_method": self.auth_method,
            "author": self.author
        }

        server_configuration_json_data = authentication_json_data
        server_configuration_json_data.update({"aaa": aaa})
        servers = self.setServersConfigurationByTypes(server_auth_types=self.server_auth_types,
                                                      server_configuration=self.server_configuration)
        for server in self.server_auth_types:
            if server in servers:
                if servers.get(server):
                    server_configuration_json_data.update({"%s" % server: servers.get(server)})
        # Convert dict to json format
        data = json.dumps(server_configuration_json_data)
        data = json.loads(data)
        self.step.genInfo(data)
        if self.postAuthenticationByGmsRest:
            response = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_AUTHENTICATION % self.a_ne, data)
        else:
            response = appliancePost(RestURL.AUTHENTICATION, data)
        return response

    def verifySSHLoginWithCorrectLoginAccount(self, src_tg, dest_sp, username=lab_credentials.get('aaa_user'), password=None):
        if password is None:
            password = lab_credentials.get('lab_password')
        self.step.genStep("From %s perform ssh to the %s appliance with correct username:%s,password:%s"
                          % (src_tg.session['name'], dest_sp['name'], username, password))
        result = self.sshLogin(src_tg, dest_sp['mgmt_addr'], username, password)
        self.restoreDefaultSshLogin()
        self.step.genInfo("Expect result is True, actual it is %s" % result)
        assert_true(result)

    def restoreDefaultSshLogin(self, sp_num=0):
        self.step.genInfo("Restore authentication login default to local")
        self.allspsessions[sp_num].execute("aaa authentication login default local")
        self.allspsessions[sp_num].execute("wr m")
        self.allspsessions[sp_num].close()
        self.reconnectSpsession(sp_num=sp_num, login=self.default_login, password=self.default_password)
        time.sleep(3)

    def reconnectSpsession(self, sp_num, login="admin", password=None):
        if password is None:
            password = lab_credentials.get('lab_password')
        self.allspsessions[sp_num].close()
        self.sps[sp_num]["login"] = login
        self.sps[sp_num]["password"] = password
        self.allspsessions[sp_num] = ApplianceSession(self.sps[sp_num])

    def sshLogin(self, src_tg, dest_sp, username, password, timeout=20):
        etx = '\x03'  # <Ctrl+C>
        self.step.genInfo('sshpass -p %s ssh -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no %s@%s'
                          % (password, username, dest_sp))
        src_tg.execute('sshpass -p %s ssh -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no %s@%s'
                             % (password, username, dest_sp), timeout=timeout)
        time.sleep(5)
        ret = src_tg.execute('en')
        self.step.genInfo("CLI: %s" % ret)
        if '#' in ret:
            self.step.genInfo("Logged in, return True")
            res = src_tg.execute('exit', timeout=10)
            return True

        res = src_tg.execute(etx, timeout=10)  # <Ctrl+C> to make sure quit password prompt
        time.sleep(1)
        self.step.genInfo(res)
        return False

    def setEmptyAAAServers(self, original_authentication, server_auth_types):
        self.step.genInfo("Set empty for radius and tacas+ server")
        json_data = original_authentication
        for i in range(len(server_auth_types)):
            json_data["%s" % server_auth_types[i]] = {}
        ret = appliancePost(RestURL.AUTHENTICATION, json_data)
        self.step.genInfo(ret)

    def getAuthenticationByRest(self):
        self.step.genInfo("Get Authentication By Rest")
        rest_data = applianceGet(RestURL.AUTHENTICATION)
        return rest_data

    def setServersConfigurationByTypes(self, server_auth_types, server_configuration):
        self.step.genInfo("Add multiple types of servers")
        auth_server_type_json_data = {}
        for server_auth_type in server_auth_types:
            servers = server_configuration.get(server_auth_type)
            server_json = {}
            for i, server in enumerate(servers):
                i = i + 1
                if "self" in server:
                    servers_json_data = {"self": "%s" % server.get('self')}
                else:
                    servers_json_data = {"self": "%d" % i}
                servers_json_data.update({"enable": True})
                if server.get('host'):
                    servers_json_data.update({"address": server.get('host')})
                if server.get('auth_port'):
                    servers_json_data.update({"auth-port": server.get('auth_port')})
                if server.get('key'):
                    servers_json_data.update({"key": server.get('key')})
                if server.get('auth_type'):
                    servers_json_data.update({"auth-type": server.get('auth_type')})
                if server.get('timeout'):
                    servers_json_data.update({"timeout": server.get('timeout')})
                if server.get('retransmit'):
                    servers_json_data.update({"retransmit": server.get('retransmit')})

                server_json.update({"%d" % i: servers_json_data})
            if server_json:
                auth_server_type_json_data.update({"%s" % server_auth_type: {"server": server_json}})
            else:
                auth_server_type_json_data.update({"%s" % server_auth_type: {}})
        return auth_server_type_json_data

    def getApplianceRestSession(self, sp, username='admin', passwd=None):
        if passwd is None:
            passwd = lab_credentials.get('lab_password')
        url = 'https://' + sp['mgmt_addr'] + '/rest/json/login'
        data = json.dumps({"user": username, "password": passwd})
        self.step.genInfo("Creating REST API connection to appliance: " + sp['mgmt_addr'] + "\n")
        session = requests.Session()
        response = session.post(url, data, headers={'Content-Type': 'application/json'}, verify=False)
        cookie = response.cookies.get_dict()
        return cookie

    def closeApplianceRestSession(self, sp, token):
        url = 'https://' + sp['mgmt_addr'] + '/rest/json/logout'
        session = requests.Session()
        if 'edgeosCsrfToken' in token:
            request = session.get(url, headers={'Content-Type': 'application/json',
                                                'X-XSRF-TOKEN': token['edgeosCsrfToken']}, cookies=token,
                                  verify=False)
        else:
            request = session.get(url, headers={'Content-Type': 'application/json'}, cookies=token, verify=False)

    def configure_NTP_alarm_time(self, spsess, update_mins=15):
        filename = "/opt/tms/lib/web/content/node/lib/ntpAlarmChecker.js"
        keyword = "const NTP_ALARM_CHECK_PERIOD.*"
        new_keyword = "const NTP_ALARM_CHECK_PERIOD = %s*60*1000;" % update_mins
        cmd = "sed -i 's/%s/%s/g' %s" % (keyword, new_keyword, filename)
        applianceCliToShell(spsess)
        spsess.execute(cmd)
        applianceShellToCli(spsess)
        spsess.execute("pm process ntpd restart")
        time.sleep(30)

    def get_ntp_status(self, sp):
        ntp_status = dict()
        spsess = self.spsession[sp['name']]
        cmd = "ntpq -np"
        applianceCliToShell(spsess)
        output = spsess.execute(cmd)
        applianceShellToCli(spsess)
        lines = output.splitlines()
        for line in lines:
            if 'remote' in line:
                fields = line.split()
            elif '======' in line:
                continue
            else:
                values = line.split()
                values[0] = values[0].lstrip('*')
                values[0] = values[0].lstrip('+')
                ntp_status[values[0]] = dict()
                for i in range(len(values)):
                    ntp_status[values[0]][fields[i]] = values[i]

        return ntp_status

    def checkalarm(self, sp=None, name=None, severity="WARNING", expected_alarm=1, retries=5):
        self.step.genStep("Verifying Alarm")
        if sp is None:
            sp = self.sp
        assert name is not None, 'Alarm name can not be None'
        appliance_id = self.getApplianceID(sp['name'])
        for retry in range(retries):
            self.step.genInfo("Verifying alarms: try %s/%s" % (retry+1, retries))
            alarms_detail = self.gmsrest.getApplianceAlarmById(appliance_id)
            alarm_count = 0
            for alarm in alarms_detail:
                self.step.genInfo(str(alarm))
                if (alarm['name'] == name) and (alarm['severity'] == severity):
                    alarm_count += 1
            if alarm_count == expected_alarm:
                break
            self.step.genInfo("Going to sleep for 60secs, before retrying alarms veriication again")
            time.sleep(60)
        assert_equal(alarm_count, expected_alarm, "Expected number of alarms not found")
        self.step.genInfo("Alarm verified")

