import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
import re
from datetime import date, timedelta

class SystemVxoaVrfDNSResolverTemp(SystemVxoaVRFTemp, FlowsHelpers):
    """
    Steps of this template:
    1. Configure DNS server in appliance
    2. Verify portal reachability and registration with configured DNS servers
    3. Verify traffic to sending to hostname and resolve the hostname from giver segment.

    author: mchavda
    """
    def init(self):
        pass

    def setUp(self):
        self.vrf_init()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        #self.tgs_info = createSpecificTgInfos(['tga', 'tgb'])
        self.apply_vrf_interface = self.drive_data["apply_vrf_interface"]
        self.BIO1 = self.drive_data["BIO"][0]
        self.flow_count = 1
        self.flow_index = 0
        self.intf_zone = {'lan0': '0', 'lan1': '0', 'wan0': '0', 'wan1': '0'}
        self.step.genStep("Testcase specific initialization started")
        self.traffic_src = self.drive_data['traffic_src']
        self.tgs_info = createSpecificTgInfos([self.traffic_src[0], self.traffic_src[1]],
                                              params_match_rule='full')
        self.tga = self.tgs_info[0]  # Traffic Generator A
        self.tgb = self.tgs_info[1]  # Traffic Generator B
        self.src_ip = self.drive_data['flow_src_ip']
        self.dst_ip = self.drive_data['flow_dst_ip']
        self.dst_ip_localdns = self.drive_data['dnsserversA']
        self.dst_ip_globaldns = self.drive_data['dnsserversB']
        self.localdns = self.drive_data['dnsdomainsA']
        self.cache_domains = self.drive_data['cachedomains']
        self.change_interface = self.drive_data['change_interface']
        self.change_TG = self.drive_data['change_TG']
        self.old_interface = self.drive_data['old_interface']
        self.old_TG = self.drive_data['old_TG']
        self.all_segments = self.drive_data['all_segments']

        self.spa_lan0 = self.drive_data['spa_ip'][0]
        self.spa_lan1 = self.drive_data['spa_ip'][1]
        self.spa_lan2 = self.drive_data['spa_ip'][2]
        self.tunnel_name = self.drive_data['tunnel_name']
        self.portal_host1 = self.drive_data['cloud_portal'][0]
        self.portal_host = self.tb_params['PORTAL_HOST']  # portal.example.com
        self.regist_account = self.tb_params['PORTAL_ACCOUNT']
        self.regist_key = self.tb_params['PORTAL_ACCOUNT_KEY']
        self.blue_segment_id = self.get_segment_id(segment=self.all_segments[0])
        self.red_segment_id = self.get_segment_id(segment=self.all_segments[1])
        self.green_segment_id = self.get_segment_id(segment=self.all_segments[2])
        self.default_segment_id = self.get_segment_id(segment="Default")
        self.ntp_server = self.drive_data['ntp_server'][0]
        self.sp_ipsla = self.drive_data['sp_ipsla'][0]

        self.init() # Testcase specific init will override this
        self.step.genStep("Testcase specific initialization done")
        self.resetFlows()
        self.beyond9100 = compareApplianceVersion(self.allspsessions[1], (lab_credentials.get('ip_0402')))
        self.beyond9200 = compareApplianceVersion(self.allspsessions[1], (lab_credentials.get('ip_0412')))
        self.beyond9430 = compareApplianceVersion(self.allspsessions[1], (lab_credentials.get('ip_0433')))
        if self.beyond9200:
            self.flow_dst_domain = self.drive_data['flow_dst_domain'][1]
        elif self.beyond9100:
            self.flow_dst_domain = self.drive_data['flow_dst_domain'][0]
        else:
            self.flow_dst_domain = self.drive_data['flow_dst_domain'][1]
        if self.beyond9430:
            self.flow_dst_domain = self.drive_data['flow_dst_domain'][0]
        self.step.genStep("Completed Initial setup")

    def cloudPortalConfig(self, sp=None, primaryIp=None, portalHost=None, verifyConnectivity=True):
        # Input orchestrator ip as host and right port in Ecorg Cloud Portal page of appliance
        self.step.genStep("Configure and verify cloud portal registartion.")
        assert_false(primaryIp is None, "domain is required for lookup")
        if sp is None:
            sp = self.sps[0]
        if portalHost is None:
            portalHost = self.portal_host
        self.step.genInfo("Host : %s" % (primaryIp))
        # "primaryIp": "<redacted-ip>","primaryPort": 443,"helpEnabled": false
        json_data = {}
        json_data['primaryIp'] = primaryIp
        json_data['primaryPort'] = '443'
        json_data['helpEnabled'] = 'false'
        resp = appliancePostBySp(RestURL.SPPORTAL_CONFIG, json_data, sp)
        #resp = appliancePost(RestURL.SPPORTAL_CONFIG, json_data)

        primaryResolvedIp = self.dnsResolve(self.tga, primaryIp)
        #tearDown needn't to verify
        if portalHost != primaryResolvedIp and verifyConnectivity:
            assert_true(self.checkPortalConnectivityStatus(primaryIp))
        time.sleep(100)

    def checkPortalConnectivityStatus(self, primaryHost):
        self.step.genStep("Check portal connectivity status")
        flag = False
        for i in range(15):
            self.step.genStep('Loop [%s]----Verify portal host connectivity' % (i))
            primaryIp = self.dnsResolve(self.tga, primaryHost)
            primaryIp = [x.strip() for x in primaryIp]
            json_data = applianceGet(RestURL.SPPORTAL_CONNECTIVITY)
            self.step.genInfo("orchestratorIp is %s,lastPortalIp is %s,connectionStatus is %s" % (primaryIp,json_data['portalExt']['lastPortalIp'],json_data['portalExt']['connectionStatus']))
            if json_data['portalExt']['lastPortalIp'] in primaryIp and json_data['portalExt']['connectionStatus'] == 1:
                flag = True
                break
            self.step.genInfo('Wait for 20 seconds.')
            time.sleep(20)
        return flag

    def configureDnsInAppliance_vrf(self, sp=None, srcinf=None, dns_servers=None, vrf_ids=None):
        self.step.genStep("Configure DNS on apliance")
        assert_false(dns_servers is None, "dns_servers is required for setting up dns")
        if sp is None:
            sp = self.sp1
        if vrf_ids is None:
            vrf_ids = [self.default_segment_id, self.default_segment_id, self.default_segment_id]
        if srcinf is None:
            srcinf = ["any","any", "any"]
        nameserver = {}

        self.beyond903 = compareApplianceVersion(self.allspsessions[0], "9.0.3")
        for index in range(len(dns_servers)):
            if self.beyond903:
                nameserver[str(index + 1)] = {"self": index + 1, "srcinf": srcinf[index], "address": dns_servers[index],
                                              "vrf_id": vrf_ids[index]}
            else:
                nameserver[str(index+1)] = {"self": index+1, "address": dns_servers[index], "vrf_id": vrf_ids[index]}

        dns_payload = {"nameserver": nameserver,
            "domain_search": {}}
        appliancePostBySp(RestURL.DNS, dns_payload, sp)

    def dnsResolve(self, tg=None, domain=None, name_server=None):
        self.step.genStep("Resolve domain name with ip on tga1")
        assert_false(domain is None, "domain is required for lookup")
        if tg is None:
            tg = self.tga
        self.step.genInfo("Executing nslookup for Domain %s" % domain)
        if name_server is None:
            cmd = "nslookup -type=A " + domain
        else:
            cmd = "nslookup -type=A " + domain + " " + name_server
        result = tg['tgsess'].execute(cmd)
        return re.findall(r'Address:\s+(.*)', result)[1:]

    def configureIPSLAForPing(self, sp, monitor_type=None, port_name='mgmt0', use_sourceport=True, use_srclabel=False):
        self.step.genStep("Configure Ping ipsla on appliance")
        ipsladata = {
            self.ipsla_manager: {
                "mgrName": self.ipsla_manager,
                "operation": {
                    self.ipsla_opr: {
                        "type": monitor_type,
                        "ip-monitor-ip": self.sp_ipsla,
                        "ka": 1,
                        "sample-int": 300,
                        "up-thresh": 3,
                        "dn-thresh": 30,
                        "loss-up-thresh": 0,
                        "loss-dn-thresh": 0,
                        "rtt-up-thresh": 0,
                        "rtt-dn-thresh": 0,
                        "port-name": port_name,
                        "metric-combination": "metric-or"
                    }
                },
                "upAction": "def-alarm",
                "downAction": "alarm",
                "enable": True,
                "enabeStr": "Yes",
                "comment": "",
                "interval": 30,
                "gms_marked": False
            }
        }

        appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, ipsladata, sp)

    def deleteIPSLARule(self, manager=None, sp=None):
        self.step.genStep('Delete IPSLA rule')
        if manager is None:
            manager = self.ipsla_manager
        if sp is None:
            sp = self.sp1
        url = RestURL.IPSLA_CONFIG_MANAGERS + "/" + manager
        applianceRestDeleteBySp(url, sp)

    def getIPTrackingStatus(self):
        match = 0
        sess = self.allspsessions[0]
        response = sess.execute("show ip-tracking manager")
        lines = response.splitlines()
        for line in lines:
            if self.ipsla_manager in line:
                match = 1
            if "Oper Status" in line and match:
                status = ''.join(line.split(':')[1:]).strip()
                return status
        return

    def checkalarm(self, sp=None, name=None, alarm_expected=False):
        self.step.genStep("Check Alarm")
        alarms = []
        if sp is None:
            sp = self.sp1
        if name is None:
            name = "IP SLA"
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        for app in appliances:
            if app['hostName'] == sp['name']:
                appliance_id = app['nePk']
        alarms_detail = self.gmsrest.getApplianceAlarmById(appliance_id)
        for alarm in alarms_detail:
            self.step.genInfo(str(alarm))
            if name in alarm['name']:
                self.step.genInfo("IPSLA Alarm %s seen on Appliance" % alarm['name'])
                alarms.append(alarm['name'])
        if alarm_expected:
            assert_true(alarms, "Expected Alarms not seen for IP SLA")
            return
        assert_false(alarms, "Unexpected Alarms seen for IP SLA")

    def checkIPSLAState(self, loop=60, expected=None):
        self.step.genStep("Verify ipsla state")
        if expected is None:
            expected = self.ipsla_state_expected
        self.step.genStep('Verify Oper Status to be %s' % expected)
        for i in range(loop):
            self.step.genInfo('Loop [%s]----Verify Oper Status to be %s' % (i, expected))
            time.sleep(15)
            status = self.getIPTrackingStatus()
            if status == expected:
                self.step.genInfo("Oper Status is %s as expected" % expected)
                return
            else:
                time.sleep(10)
        assert_true(False, "Status not changed as expected after multiple loops.")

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

    def verifyNTPMgmtSvc(self, sp, ntp_server, datetime=None):
        self.step.genInfo("Verifying Mgmt Svcs NTP")
        if not datetime:
            yesterday_date = (date.today() - timedelta(days=2)).strftime('%Y/%m/%d')
            datetime = yesterday_date + " " + self.origDatetime.split()[1]
        self.configureNTP(sp, '', datetime)
        # Configure ntp server
        self.configureNTP(sp, ntp_server, datetime)
        time.sleep(10)
        curr_datetime = self.getNTPdetails(sp)[1]
        if self.origDatetime.split()[0] == curr_datetime.split()[0]:
            return 1
        return 0

    def after(self):
        pass

    def tearDown(self):
        try:
            self.after()
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.abortSpTraffic(src=self.sp1, only_source=True)
            self.configureDnsInAppliance_vrf(dns_servers=[self.dst_ip_globaldns[0],self.dst_ip_globaldns[1]])
            self.cloudPortalConfig(primaryIp=self.portal_host)
            self.step.genStep("Restore settings as part of Tear down process.")
            self.resetFlows()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
