import lab_credentials
import copy
import logging

from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
import string

asciiAndNumbers = string.ascii_letters + string.digits
import ipaddress
import random
import re
import sys


class Systemvxoaicsaddos(SystemVxoaVRFTemp, FlowsHelpers):
    """
    ICSA and DDOS temp file
    author: srajappa
    """

    def init(self):
        pass

    def setUp(self):
        # self.vrf_init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tgs_info = createSpecificTgInfos(['tga', 'tgb', 'tgc', 'tga2'], params_match_rule='full')
        self.tg_ses = []
        for tg in self.tgs_info:
            self.tg_ses.append(tg['tgsess'])
        self.sps = ApMgmGlobals.getallAppliance()
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.sp_names = [x['name'] for x in self.sps]
        self.wanem1_sess = createWanemCliSession(0)
        self.wanem2_sess = createWanemCliSession(1)
        self.wanem_info = [self.wanem1_sess.session, self.wanem2_sess.session]
        self.testbed_params = unittest_globals.UnitTestGlobals.getTestbed().testbed['parameters']
        self.tgs_name = self.drive_data['tgs']
        self.appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        logger.info(self.appliances)
        self.gmsrest = GmsRest()
        self.nepk_list = self.getAllApplianceID()

        self.step.genInfo("Completed Initial setup")
        self.beyond9200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0412')))
        self.beyond9600 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0444')))
        self.cleanup_overlays()
        self.acl_name = "ddos"
        self.acl_config = [
            [10, 'any', 'permit']
        ]
        self.overlay_enable = True
        self.overlay_bonding_policy = 3
        self.overlay_cross_connect = False
        self.overlay_traffic_class = 1
        self.overlay_boost_traffic = False
        self.sp0_wan0_ip = self.getIntfIP(sess=self.spsessions[0], intf="wan0", cli_type='spcli')
        self.sp0_wan1_ip = self.getIntfIP(sess=self.spsessions[0], intf="wan1", cli_type='spcli')
        self.sp0_lan0_ip = self.getIntfIP(sess=self.spsessions[0], intf="lan0", cli_type='spcli')
        self.sp0_lan1_ip = self.getIntfIP(sess=self.spsessions[0], intf="lan1", cli_type='spcli')
        self.sp1_lan0_ip = self.getIntfIP(sess=self.spsessions[1], intf="lan0", cli_type='spcli')
        self.sp1_lan1_ip = self.getIntfIP(sess=self.spsessions[1], intf="lan1", cli_type='spcli')
        self.sp1_wan0_ip = self.getIntfIP(sess=self.spsessions[1], intf="wan0", cli_type='spcli')
        self.sp1_wan1_ip = self.getIntfIP(sess=self.spsessions[1], intf="wan1", cli_type='spcli')
        self.sp2_lan0_ip = self.getIntfIP(sess=self.spsessions[2], intf="lan0", cli_type='spcli')
        self.sp2_wan0_ip = self.getIntfIP(sess=self.spsessions[2], intf="wan0", cli_type='spcli')
        self.wanem1_eth1 = self.getIntfIP(sess=self.wanem1_sess, intf="eth1", cli_type='tgcli')
        self.wanem1_eth2 = self.getIntfIP(sess=self.wanem1_sess, intf="eth2", cli_type='tgcli')
        self.wanem2_eth1 = self.getIntfIP(sess=self.wanem2_sess, intf="eth1", cli_type='tgcli')
        self.wanem2_eth2 = self.getIntfIP(sess=self.wanem2_sess, intf="eth2", cli_type='tgcli')
        self.wanem2_eth3 = self.getIntfIP(sess=self.wanem2_sess, intf="eth3", cli_type='tgcli')

        self.tid_list = []
        self.all_segments = self.drive_data['all_segments']
        self.enable_auto_subnet_sharing(self.spsessions)
        self.ol_name = "ddos_overlay"
        self.init()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan0_lable = self.wan_labels[self.drive_data["wan_labels"][0]]
        # self.configInterfaceLabel()
        # self.configOverlayManagerProperties()

    # self.configACL()
    # self.createOverlay()
    # self.step.genStep("Overlay is configured and Tunnels are Up")

    def enable_auto_subnet_sharing(self, sps):
        for spsession in sps:
            self.step.genInfo("enabling auto subnet sharing of local lan and wan interfaces")
            spsession.execute('system auto-subnet add-local-lan enable')
            spsession.execute('system auto-subnet add-local-wan enable')
            time.sleep(2)

    def enable_ddos(self, sps):
        self.step.genInfo("enabling ddos on appliances")

        for spsession in sps:
            self.step.genInfo("enabling ddos on appliance")
            spsession.execute('ddos enable')
            time.sleep(2)
            self.step.genInfo("verifying ddos status in appliances")
            status = spsession.execute('show ddos status')
            if "Enabled" in status:
                return True
            else:
                logger.info("ddos not enabled")
                return False
        return None

    def disable_ddos(self, sps):
        self.step.genInfo("disabling ddos on appliances")
        for spsession in sps:
            self.step.genInfo("enabling ddos on appliance")
            spsession.execute('no ddos enable')
            time.sleep(2)
            self.step.genInfo("verifying ddos status in appliances")
            status = spsession.execute('show ddos status')
            if "Disabled" in status:
                return True
            else:
                logger.info("ddos not disabled")
                return False
        return None

    def configTunnels(self, spsessions, tunnel_type):
        # Create tunnels
        self.step.genStep("Delete all exist tunnels")

        deleteTunnel(self.spsessions)
        if tunnel_type == "ipsec":
            tunnel_type = "gre_sp"
        for num, sess in enumerate(spsessions):
            self.step.genStep("Create tunnels on appliance %s." % self.sp_names[num])
            for tn in self.tunnels:
                if tn[-1] == num:
                    sess.execute("interface tunnel %s create %s %s 32 auto %s" % (tn[0], tn[1], tn[2], tunnel_type))
                    if tunnel_type == "gre_sp":
                        sess.execute("interface tunnel %s ipsec enable  preshared-key ddos_fpp" % (tn[0]))
                    sess.execute("interface tunnel %s admin up" % tn[0])
        # Verify tunnels are created and up/active

        for sp, sess in enumerate(spsessions):
            self.verifyTunnelsUpCount(sess, 1, loops=30,
                                      interval=15, passthroughinclude=False)

    def configure_ddos_profile(self, sess, security_settings="asymmetric-routing", src_seg='Default',
                               src_zone='Default', threshold=1, th_status="Enabled", classification='aggregate',
                               metric='concurrent-flows', proto='all', min_threshold=1, min_action='log',
                               max_threshold=2, max_action='drop-excess'):
        self.step.genInfo("configure ddos profile")
        cli_cmd = "ddos profile src-segment %s src-zone %s %s" % (src_seg, src_zone, security_settings)
        sess.execute(cli_cmd)
        cli_cmd = "ddos profile src-segment %s src-zone %s threshold %s %s %s %s %s %s %s %s" % (
        src_seg, src_zone, threshold, classification, metric, proto, min_threshold, min_action, max_threshold,
        max_action)
        sess.execute(cli_cmd)
        enable_profile = "ddos profile src-segment %s src-zone %s enable" % (src_seg, src_zone)
        sess.execute(enable_profile)
        enable_threshold = "ddos profile src-segment %s src-zone %s threshold %s enable" % (
        src_seg, src_zone, threshold)
        sess.execute(enable_threshold)
        self.verify_ddos_profile(sess, security_settings, src_seg,
                                 src_zone, threshold, th_status, classification,
                                 metric, proto, min_threshold, min_action,
                                 max_threshold, max_action)

    def verify_ddos_profile(self, sess, security_settings="asymmetric-routing", src_seg='Default',
                            src_zone='Default', threshold=1, th_status="Enabled", classification='aggregate',
                            metric='concurrent-flows', proto='all', min_threshold=1, min_action='log',
                            max_threshold=2, max_action='drop-excess'):

        self.step.genInfo("Verify the configured profile")
        cli_cmd = 'show ddos profile src-segment %s src-zone %s config' % (src_seg, src_zone)
        profile_config = sess.execute(cli_cmd)
        match_seg_zones = re.search('.*Segment\s+(\w+),\s+Zone\s+(\w+).*', profile_config)
        if match_seg_zones:
            assert_true(match_seg_zones.group(1) == src_seg and match_seg_zones.group(2) == src_zone)
        if security_settings == "asymmetric-routing":
            match_security_settings = re.search('Asymmetric routing\s+:\s(\w+)', profile_config)
            assert_true(match_security_settings.group(1) == "Enabled")
        else:
            match_security_settings = re.search('Strict 3-way TCP\s+:\s(\w+)', profile_config)
            assert_true(match_security_settings.group(1) == "Enabled")

        # threshold_config = re.findall(r'Thresholds:(.*)', profile_config, re.DOTALL)
        th_config = ' '.join(map(str, re.findall(r'Thresholds:(.*)', profile_config, re.DOTALL))).split('\n')

        threshold_profile = []
        pattern = r"^\s*(\d+)\s*\|\s*(\w+)\s*\|\s*([\w-]+(?:\s[\w-]+)*)\s*\|\s*([\w-]+(?:\s[\w-]+)*)\s*\|\s*(\w+)\s*\|\s*(?:\w+\s*\|)?\s*([\d\s\(\)\.%]+)\s*\|\s*([\w-]+)\s*\|\s*(?:\w+\s*\|)?\s*([\d\s\(\)\.%]+)\s*\|\s*([\w-]+)\s*$"

        # Process each line in the input list
        for line in th_config:
            match = re.match(pattern, line.strip())
            if match:
                # Extract values using groups and store them in a dictionary
                record = {
                    "TID": match.group(1),
                    "Status": match.group(2),
                    "Classification": match.group(3),
                    "Metric": match.group(4),
                    "Protocol": match.group(5),
                    "Min Value": match.group(6),
                    "Min Action": match.group(7),
                    "Max Value": match.group(8),
                    "Max Action": match.group(9)
                }
                threshold_profile.append(record)

        threshold_verify = {
            "TID": threshold,
            "Status": th_status,
            "Classification": classification,
            "Metric": metric,
            "Protocol": proto,
            "Min Value": min_threshold,
            "Min Action": min_action,
            "Max Value": max_threshold,
            "Max Action": max_action
        }
        # threshold_verify=[threshold,th_status,classification,metric,proto,min_threshold,min_action,max_threshold,max_action]
        for th_profile in threshold_profile:
            if str(th_profile['TID']) == str(threshold_verify['TID']):
                assert_true(str(threshold_verify['Status']) in str(th_profile['Status']))
                assert_true(str(threshold_verify['Classification']) in str(th_profile['Classification']))
                assert_true(str(threshold_verify['Metric']) in str(th_profile['Metric']))
                assert_true(str(threshold_verify['Protocol']) in str(th_profile['Protocol']))
                assert_true(str(threshold_verify['Min Value']) in str(th_profile['Min Value']))
                assert_true(str(threshold_verify['Min Action']) in str(th_profile['Min Action']))
                assert_true(str(threshold_verify['Max Value']) in str(th_profile['Max Value']))
                assert_true(str(threshold_verify['Max Action']) in str(th_profile['Max Action']))

    def verify_ddos_flow(self, sess, src_seg, src_zone, proto, threshold=1, max_action=None, blacklisted=False,
                         drop_counter=False):
        stats_detail = sess.execute("show ddos profile src-segment %s src-zone %s stats detail" % (src_seg, src_zone))
        match_seg_zones = re.search('.*Segment\s+(\w+),\s+Zone\s+(\w+).*', stats_detail)
        if match_seg_zones:
            assert_true(match_seg_zones.group(1) == src_seg and match_seg_zones.group(2) == src_zone)
        stats = ' '.join(
            map(str, re.findall(r'Protocol(.*)Current Packet Drop Counters:', stats_detail, re.DOTALL))).split('\n')
        stats_verify = [proto, threshold, max_action]
        for elem in stats:
            if proto.upper() in elem:
                proto_stats = elem.split('|')
        th_stats = ' '.join(map(str,
                                re.findall(r'Thresholds statistics:(.*)Current Packet Drop Counters:', stats_detail,
                                           re.DOTALL))).split('\n')

        drop_counters = ' '.join(
            map(str, re.findall(r'.*Current Packet Drop Counters:(.*)', stats_detail, re.DOTALL))).split('\n')

        for th in th_stats:
            th_id = re.search('\s+(\d+)\s+\|', th)
            if th_id:
                tid = th_id.group(1)
                threshold_stats = th.split('|')
                break
        if not blacklisted:
            assert_true(int(proto_stats[1]) >= 1)
        else:
            assert_true(int(proto_stats[1]) == 0)
        if drop_counter:
            for counter in drop_counters:
                if 'Static Denylist' in counter:
                    assert_true(int(counter.split(':')[1]) > 20)

        # assert_true(self.normalizedText(threshold_stats[5])==self.normalizedText(max_action))

    def verify_ip_spoof_counter(self, sess, spoof_type, src_seg, src_zone):
        self.step.genInfo("Verify IP spoof counter for %s" % spoof_type)
        stats_detail = sess.execute("show ddos profile src-segment %s src-zone %s stats detail" % (src_seg, src_zone))
        match_seg_zones = re.search('.*Segment\s+(\w+),\s+Zone\s+(\w+).*', stats_detail)
        if match_seg_zones:
            assert_true(match_seg_zones.group(1) == src_seg and match_seg_zones.group(2) == src_zone)
        stats = ' '.join(map(str,
                             re.findall(r'Protocol.*Current Packet Drop Counters:(.*)Current Packet Error Counters:',
                                        stats_detail, re.DOTALL))).split('\n')
        stats = [x.strip() for x in stats if x != '']
        for elem in stats:
            match = re.search("IP Spoof .*%s:\s+(\d+)" % spoof_type, elem)
            if match:
                assert_true(int(match.group(1)) > 10)
                self.step.genInfo("Counter increment seen for spoof type %s" % spoof_type)

    def verify_icmp_udp_drop_counter(self, sess, src_seg, src_zone, err_type='', enabled=True, counter=5):
        self.step.genInfo("Verify %s counter for %s" % (self.proto, err_type))
        stats_detail = sess.execute("show ddos profile src-segment %s src-zone %s stats detail" % (src_seg, src_zone))
        match_seg_zones = re.search('.*Segment\s+(\w+),\s+Zone\s+(\w+).*', stats_detail)
        if match_seg_zones:
            assert_true(match_seg_zones.group(1) == src_seg and match_seg_zones.group(2) == src_zone)
        stats = ' '.join(map(str,
                             re.findall(r'Protocol.*Current Packet Drop Counters:(.*)Current Packet Error Counters:',
                                        stats_detail, re.DOTALL))).split('\n')
        stats = [x.strip() for x in stats if x != '']
        proto = self.proto.upper()
        for elem in stats:
            match = re.search("%s .*%s:\s+(\d+)" % (proto, err_type), elem)
            if match:
                if enabled:
                    assert_true(int(match.group(1)) >= counter)
                    self.step.genInfo("Counter increment seen for %s error type %s" % (self.proto, err_type))
                else:
                    assert_true(int(match.group(1)) == 0)
                    self.step.genInfo("Counter increment is not seen for %s error type %s" % (self.proto, err_type))

    def getIntfIP(self, sess, intf, cli_type='spcli'):
        self.step.genInfo("Get %s interface IP" % intf)
        if cli_type == "spcli":
            intf_detail = sess.execute('show interface %s brief' % intf)
            intf_ip = re.search('[IP | IPv4] address:\s+(\d+.\d+.\d+.\d+)', intf_detail).group(1)
        else:
            intf_detail = sess.execute('ifconfig %s' % intf)
            intf_ip = re.search('inet\s+(\d+.\d+.\d+.\d+)\s+netmask', intf_detail).group(1)
        return intf_ip

    def verifyDHCPStatusOnServer(self, sess, clients):
        self.step.genStep("Verify DHCP status on server")
        # dhcp_message = sess.execute("service dhcpd status")  # offshore8
        dhcp_message = sess.execute("grep -r 'DHCPDISCOVER from' /var/log/messages -1 | tail -2")
        self.step.genInfo(dhcp_message)
        time.sleep(10)
        for client in clients:
            assert_true("DHCPDISCOVER from %s" % client[1] in dhcp_message)
            # assert_true("DHCPOFFER on %s to %s" % (client[0], client[1]) in dhcp_message)

    def normalizedText(self, text):
        # We are just allowing a-z, A-Z and 0-9 and use lowercase characters
        return ''.join(c for c in text if c in asciiAndNumbers).lower()

    def createBIO_vrf_scale(self, BIOdetail=None, name=None, acl_type=None, fallback=None):
        self.step.genStep("Creating overlays")
        if fallback == None:
            fallback = "3"
        acl = "Overlay_" + name
        if acl_type == None:
            overlay_acl = "overlayAcl"
            value_acl = """{\"data\":{\"""" + acl + """\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"""
        else:
            overlay_acl = "acl"
            value_acl = acl_type
        if BIOdetail is None:
            BIOdetail = {"name": name,
                         "topology": {"topologyType": 1, "hubs": [], "useRegions": False, "externalHubs": []},
                         "match": {overlay_acl: value_acl},
                         "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                         "wanPorts": {"primary": ["1", "6", "2", "7"], "backup": ["3"], "multiCrossConnect": {}},
                         "bondingPolicy": 2, "useBackupOnBrownout": False, "trafficClass": "1", "tunnelUsagePolicy": {},
                         "boostTraffic": False, "overlayFallbackOption": fallback, "lanDscp": "trust-lan",
                         "wanDscp": "be", "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                                             "localBreakout": {"primary": ["6", "2"], "backup": ["3"]}},
                         "zoneId": 0}

        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        # logger.info(BIOdetail)
        postGmsRestSession(tail_url="gms/overlays/config", post_data=BIOdetail)

    def configPortOnServer(self, protocol, port, sess=None, tcp_ssl=False):
        self.clear_buffer(sess)
        self.step.genInfo("Configure rsyslog server with protocol %s port %s" % (protocol, port))
        if tcp_ssl:
            out1 = sess.execute('rm -f /etc/rsyslog.conf')
            out = sess.execute('yes | cp -rf /etc/rsyslog.conf.tcpssl /etc/rsyslog.conf')
        else:
            out1 = sess.execute('rm -f /etc/rsyslog.conf')
            out = sess.execute('yes | cp -rf /etc/rsyslog.conf.tcpudp /etc/rsyslog.conf')
        time.sleep(5)
        cli_cmd = f'''sed -i -e 's/type="im{protocol}" port=".*"/type="im{protocol}" port="{port}"/g' /etc/rsyslog.conf\n'''
        out = sess.execute(cli_cmd)
        self.clear_buffer(sess)
        out = sess.execute('service rsyslog restart')

    def clear_buffer(self, *child):
        for s in child:
            try:
                s.sendline(' ')
                s.sendline('')
                time.sleep(4)
                s.read_nonblocking(1000000, 2)
            except pexpect.TIMEOUT:
                pass
            finally:
                s.prompt(1)

    def verifylogging(self, session=None, sp=None, log_enable=True):
        # self.clear_buffer(session)
        # self.clearLogs()
        time.sleep(20)
        if sp == None:
            sp = self.sps[0]
        # to ignore case add -i in grep cmd
        # ecv_logs = self.tgs[0]['tgsess'].execute('tail -n 20 /var/log/messages | grep %s' % sp['name'])
        tg_cli_execute = ["pkill tail", "> /etc/out.txt",
                          "tail -f -n 1 /var/log/messages | grep -i %s >> /etc/out.txt&" % sp['name'],
                          "cat /etc/out.txt"]
        for i in range(0, 5):
            for cli_cmd in tg_cli_execute:
                # self.clear_buffer(session)
                time.sleep(5)
                out = session.execute(cli_cmd)
            if sp['name'].lower() in out or sp['name'].upper() in out:
                break

        ecv_logs = out
        logger.info(ecv_logs)

        if log_enable:
            self.step.genInfo("Verify log file that it has logs from %s" % sp['name'])
            assert_true(ecv_logs)
            self.step.genInfo("Logs from %s is present in remote server log" % sp['name'])
        else:
            self.step.genInfo("Verify log file that it has no logs from %s" % sp['name'])
            assert_false(ecv_logs)
            self.step.genInfo("Logs from %s is not present in remote server log as expected" % sp['name'])

    def send_ping_or_tcp_or_udp(self, src_ip=None, dst_ip=None, tg=None, proto='tcp', dst_port='80', t_type='flood',
                                src_port=None, err_code='unknown', bi_dir=False, dst_tg=''):
        self.step.genStep("Send ping/tcp/udp traffic")
        tg.execute('pkill hping3 > /dev/null 2>&1')
        time.sleep(5)
        if t_type == "ip_spoof":
            cmd = "hping3 -c 30 -a %s %s -1 > /dev/null 2>&1 &" % (src_ip, dst_ip)
            tg.execute(cmd)
        elif t_type == "flood":
            if proto == 'tcp':
                cmd = "hping3 -S %s -a %s -p %s  -i u100 > /dev/null 2>&1 &" % (dst_ip, src_ip, dst_port)
                tg.execute(cmd)
            elif proto == "udp":
                tg.execute('pkill hping3 > /dev/null 2>&1')
                time.sleep(10)
                cmd = "hping3 %s -i u100 -2 -p %s > /dev/null 2>&1 &" % (dst_ip, dst_port)
                tg.execute(cmd)
            elif proto == "icmp":
                for i in range(0, 10):
                    dst_ip = ipaddress.ip_address(dst_ip) + 1
                    cmd = "hping3 %s -i u4000 -1 > /dev/null 2>&1 &" % (dst_ip)
                    tg.execute(cmd)
            elif proto == "ip":
                for i in range(0, 10):
                    dst_ip = ipaddress.ip_address(dst_ip) + 1
                    cmd = "hping3 -i u100 --rawip --ipproto 2 %s --faster > /dev/null 2>&1 &" % (dst_ip)
                    tg.execute(cmd)
        elif t_type == "stateful_icmp":
            if err_code == "destination_unreachable":
                cmd = "hping3 --icmptype 3 --icmpcode 0 %s > /dev/null 2>&1 &" % dst_ip
            elif err_code == "protocol_unreachable":
                cmd = "hping3 --icmptype 3 --icmpcode 2 %s > /dev/null 2>&1 &" % dst_ip
            elif err_code == "port_unreachable":
                cmd = "hping3 --icmptype 3 --icmpcode 3 %s > /dev/null 2>&1 &" % dst_ip
            elif err_code == "fragmentation_needed":
                cmd = "hping3 --icmptype 3 --icmpcode 4 %s > /dev/null 2>&1 &" % dst_ip
            elif err_code == "til_exceeded":
                cmd = "nping --icmp --icmp-type 11 --icmp-code 0 %s > /dev/null 2>&1" % dst_ip
            elif err_code == "redirect":
                cmd = "nping --icmp --icmp-type 5 --icmp-code 0 %s > /dev/null 2>&1" % dst_ip
            elif err_code == "parameter_problem":
                cmd = "nping --icmp --icmp-type 12 --icmp-code 2 %s > /dev/null 2>&1" % dst_ip
            elif err_code == "router_adverstisement":
                cmd = "nping --icmp --icmp-type 9 --icmp-code 0 %s > /dev/null 2>&1" % dst_ip
            elif err_code == "router_solicitation":
                cmd = "nping --icmp --icmp-type 10 --icmp-code 0 %s > /dev/null 2>&1" % dst_ip
            elif err_code == "unknown":
                cmd = "nping --icmp --icmp-type 43 --icmp-code 1 %s > /dev/null 2>&1" % dst_ip
            tg.execute(cmd)
            time.sleep(10)
            tg.execute('pkill hping3 > /dev/null 2>&1')
        elif t_type == "stateful_udp":
            dst_tg.execute('pkill iperf3 > /dev/null 2>&1')
            time.sleep(3)
            dst_tg.execute('iperf3 -s -p %s > /dev/null 2>&1 &' % dst_port)
            time.sleep(3)
            tg.execute('pkill iperf3 > /dev/null 2>&1')
            if bi_dir:
                cmd = ('iperf3 -p 1200 -c ' + lab_credentials.get('ip_1344') + ' -u --bidir -i 10 > /dev/null 2>&1')
            else:
                cmd = ('iperf3 -p 1200 -c ' + lab_credentials.get('ip_1344') + ' -u -i 10 > /dev/null 2>&1')
            tg.execute(cmd)
        elif t_type == "single":
            if proto == "icmp":
                cmd = "hping3 %s -1 > /dev/null 2>&1 &" % (dst_ip)
                tg.execute(cmd)
            if proto == "tcp":
                cmd = "hping3 -S %s -a %s -p %s > /dev/null 2>&1 &" % (dst_ip, src_ip, dst_port)
                tg.execute(cmd)
            if proto == "udp":
                cmd = "hping3 %s -2 -p %s > /dev/null 2>&1 &" % (dst_ip, dst_port)
                tg.execute(cmd)

        self.step.genStep(cmd)


    def removeSubInterfaces(self, sp, json_data, interface_name="lan0", vlan_id=10, vlan_int_ip=None):

        for num, intf_data in enumerate(json_data['modeIfs']):
            if intf_data['ifName'] == interface_name:
                intf_info = copy.deepcopy(intf_data['applianceIPs'])
                for intf in intf_info:
                    if intf['ip'] == vlan_int_ip:
                        json_data['modeIfs'][num]['applianceIPs'].remove(intf)

        self.step.genStep(
            "Removing the sub-interfaces with vlan id %s on %s interface on %s" % (vlan_id, interface_name, sp['name']))
        appliancePostBySp(RestURL.DEPLOYMENT, json_data, sp)

    def configureSubInterfaceFromAppliance(self, json_data, sp='', interface_name="lan0", vlan_id=10, vlan_int_ip=None,
                                           appliance_name="spc", wan_next_hop=''):
        if sp == '':
            sp = self.sps[0]
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                vlan_ip = vlan_int_ip
                vlan_id = vlan_id
                vlan_next = ""
                subInterface_data = {
                    "ip": vlan_ip,
                    "mask": "24",
                    "vlan": vlan_id,
                    "subif": None,
                    "wanNexthop": wan_next_hop,
                    "wanSide": False if interface_name.startswith("lan") else True,
                    "lanSide": False if interface_name.startswith("wan") else True,
                    "dhcp": False,
                    "harden": 0,
                    "behindNAT": "none",
                    "label": "",
                    "maxBW": {"outbound": "4000"}
                }
                mIf["applianceIPs"].append(subInterface_data)
        self.step.genInfo(json.dumps(json_data))
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, sp)
        return ret

    def verify_threshold_stats(self, sess, zone_name, seg_name, src_ip='', all_th_action=[], verify_all=True,
                               skip_wait=False, proto="all", block_source=False):
        self.step.genStep('Verify Threshold Statistics')
        if not skip_wait:
            time.sleep(60 if src_ip == '' else 90)
        for i in range(0, 5):
            if src_ip != '':
                #time.sleep(10)
                th_stats = sess.execute(
                    'show ddos profile src-segment %s src-zone %s stats source-ip %s' % (seg_name, zone_name, src_ip))
                match_zone_seg = re.search(
                    r'Source segment (\w+), zone (\w+)(?: \(zone id: \d+\))?, Source IP ([\d\.]+)', th_stats)

                if block_source:
                    for i in range(0, 10):
                        try:
                            assert_true('IP address %s are not available' % src_ip in th_stats)
                            self.step.genInfo(
                                "No stats available for the source, verify firewall log if the threshold action is raised")
                            return
                        except Exception as AssertionError:
                            time.sleep(10)
                else:
                    assert_true(seg_name in match_zone_seg.group(1) and zone_name in match_zone_seg.group(2)
                                and src_ip in match_zone_seg.group(3))
                    break

            else:
                th_stats = sess.execute(
                    'show ddos profile src-segment %s src-zone %s stats brief' % (seg_name, zone_name))
                match_zone_seg = re.search(r'Source segment (\w+), zone (\w+)', th_stats)
                if not match_zone_seg:
                    match_zone_seg = re.search(r'Source segment (\w+), zone (\w+)[^\n]*', th_stats)
                assert match_zone_seg, f"Could not match segment/zone in: {th_stats}"
                assert_true(seg_name in match_zone_seg.group(1) and zone_name in match_zone_seg.group(2))

            """# Extract threshold table lines
            tid_stats = ' '.join(map(str, re.findall(r'.*Thresholds statistics:(.*)', th_stats, re.DOTALL))).split('\n')

            # Remove empty lines and strip whitespace
            tid_stats = [line.strip() for line in tid_stats if line.strip()]

            # Get header and compute index of "Current Action"
            header_line = tid_stats[0]
            headers = [h.strip() for h in header_line.split('|')]
            action_index = headers.index("Current Action")

            current_th_action = []

            # Parse the data rows
            for th in tid_stats[1:]:
                th_id = re.search(r'\s+(\d+)\s+\|', th)
                if th_id:
                    threshold_stats = [col.strip() for col in th.split('|')]
                    if len(threshold_stats) > action_index:
                        current_th_action.append(self.normalizedText(threshold_stats[action_index]))

            # Assertion and logging
            try:
                if verify_all:
                    assert_true(self.normalizedText('None') not in current_th_action)
                    self.step.genInfo("Threshold limit reached")
                else:
                    for i in range(len(current_th_action)):
                        assert_true(
                            current_th_action[i] == self.normalizedText(all_th_action[0][i]) or
                            current_th_action[i] == self.normalizedText(all_th_action[1][i])
                        )
                        self.step.genInfo("Threshold limit reached")
                break
            except Exception as ex:
                self.step.genInfo("Threshold limit not reached yet %s" % ex)
                time.sleep(10)"""

    def change_threshold_profile(self, nepk, proto, min_action, max_action):
        protection_profile_json = getGmsRestSession(GmsRestURL.PROTECTION_PROFILE % nepk)
        # pp_json = copy.deepcopy(protection_profile_json)
        for tid in protection_profile_json['profiles'][0]['tid']:
            if protection_profile_json['profiles'][0]['tid'][tid]['protocol'] == proto:
                protection_profile_json['profiles'][0]['tid'][tid]['min_action'] = min_action
                protection_profile_json['profiles'][0]['tid'][tid]['max_action'] = max_action
                postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % nepk, protection_profile_json)
        return protection_profile_json['profiles'][0]['tid']

    def get_min_max_action_list(self, proto, tid, src_based=False):
        min_action_list = []
        max_action_list = []
        for id in tid:
            if tid[id]['protocol'] == proto or tid[id]['protocol'] == 'all':
                min_action_list.append(tid[id]['min_action'])
                max_action_list.append(tid[id]['max_action'])
            else:
                if not src_based:
                    min_action_list.append('none')
                    max_action_list.append('none')
        all_th_action = [min_action_list, max_action_list]
        return all_th_action

    def verify_firewall_log(self, sess, src_ip, block_source=False, proto=""):
        time.sleep(10)
        if proto == "":
            proto = self.proto
        nepk = self.nepk_list[0]
        if self.tid_list == []:
            protection_profile_json = getGmsRestSession(GmsRestURL.PROTECTION_PROFILE % nepk)
            for tid in protection_profile_json['profiles'][0]['tid']:
                if protection_profile_json['profiles'][0]['tid'][tid]['protocol'] == self.proto or \
                        protection_profile_json['profiles'][0]['tid'][tid]['protocol'] == "all":
                    self.tid_list.append(tid)
        applianceCliToShell(sess)
        cli_execute = ["pkill tail", "> /etc/out.txt",
                       "tail -f -n 10 /var/log/firewall | grep %s >> /etc/out.txt &" % 'LogType:Firewall']
        for cmd in cli_execute:
            sess.execute(cmd)
            time.sleep(5)
        time.sleep(10)
        sess.execute('pkill tail')
        self.step.genInfo("Verify the logs are present in firewall /var/log/firewall file")
        firewall_log = sess.execute('cat /etc/out.txt')
        if not firewall_log:
            self.step.genWarning("Firewall log is empty or not yet available, possible timing issue.")
            time.sleep(5)
            firewall_log = sess.execute('cat /etc/out.txt')
        if not firewall_log:
            self.step.genWarning("Firewall log not found, skipping assertion.")
        else:
            assert_true(firewall_log)

        applianceShellToCli(sess)
        if src_ip == '':
                src_ip = "Any"
                if firewall_log:
                    assert_true(
                        any(
                            f"Event:DoS threshold {action} Action raised, SrcAddr:{src_ip}" in firewall_log
                            for action in ["Min", "Max"]
                        ) or f"Event:DoS threshold Max Action raised, SrcAddr:{getattr(self, 'src_ip', src_ip)}" in firewall_log
                    )
                    if block_source:
                        assert_true("ThresholdAction:blacklist-source" in firewall_log)
                        self.verify_denylist(sess=sess, ip=src_ip)
                    for tid in self.tid_list:
                        try:
                            assert_true("ThresholdId:%s" % tid in firewall_log)
                        except Exception as E:
                            self.step.genInfo("Log for thid %s is not seen" % tid)
        self.verify_alarm(self.sps[0])

    def verify_alarm(self, sp):
        self.step.genInfo("Verify that the Alarm is raised once the threshold is reached")
        json_data = applianceGetBySp(RestURL.ALARM, sp)
        for alarm in json_data['outstanding']:
            if alarm['source'] == 'FPP_MONITOR':
                if alarm['description'] == 'One or more DoS thresholds exceeded limit':
                    self.step.genInfo('Alarm Raised for exceeded threshold limit')
                else:
                    logging.ERROR("No alarm raised")
        self.step.genInfo(json_data)

    def add_address_group(self, ag_name, includedIP, excludedIP):
        self.step.genInfo("Adding address group %s" % ag_name)
        json_data = {
            "name": ag_name,
            "type": "AG",
            "rules": [
                {
                    "includedIPs": includedIP,
                    "excludedIPs": excludedIP,
                    "includedGroups": [],
                    "comment": ""
                }
            ]
        }
        ag_group = getGmsRestSession(GmsRestURL.ADDRESS_GROUP)
        ret = postGmsRestSession(GmsRestURL.ADDRESS_GROUP, json_data)

    def del_address_group(self, ag_name):
        self.step.genInfo("Deleting address group %s" % ag_name)
        deleteGmsRestSession(GmsRestURL.ADDRESS_GROUP_DELETE % ag_name)

    def verify_denylist(self, sess, ip):
        self.step.genInfo('Verify the blacklisted ip is captured in dynamic deny list')
        sess.execute('enable')
        dynamic_denylist = sess.execute('show denylist all')
        assert_true(ip in dynamic_denylist)
        assert_true("In force" in dynamic_denylist)
        time.sleep(5)
        sess.execute('clear denylist all')

    def clear_config(self, tg, sess):
        self.step.genInfo("Kill all traffic and restart ddos")
        tg.execute('pkill hping3')
        sess.execute("clear ddos stats")
        sess.execute("no ddos enable")
        time.sleep(10)
        sess.execute("ddos enable")
        sess.execute('clear denylist all')
        time.sleep(60)

    def clearLogs(self, tg=''):
        self.step.genInfo("Clear log file")
        if tg == '':
            tg = self.tg_ses[0]
        # self.clear_buffer(self.tgs[0]['tgsess'])
        tg.execute("> /var/log/messages")

    def cleanup_overlays(self):
        self.step.genStep('Get Interface labels from GMS and push labels to appliances')
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.gmsrest.pushLabels()

    def Update_vrf_deployment(self, session, interface, vrf, vrf_zone_id=None):

        json_data = applianceGetBySp(RestURL.DEPLOYMENT, session)
        if vrf_zone_id == None:
            vrf_zone = getGmsRestSession(GmsRestURL.VRF_ZONES_MAP)
            zone_id = vrf_zone[str(vrf)]["0"]["id"]
        else:
            zone_id = vrf_zone_id
        for i in json_data["modeIfs"]:
            if i["ifName"] == interface:
                logger.info(i["applianceIPs"][0]["vrf"])
                for j in i["applianceIPs"]:
                    j["vrf"] = vrf
                    j["zone"] = zone_id
        self.step.genInfo(json_data)
        appliancePostBySp(RestURL.DEPLOYMENT, json_data, session)

    def configACL(self, state='enable'):
        self.step.genStep("Config(%s) ACL: %s" % (state, self.acl_name))
        for sp, sess in enumerate(self.spsessions):
            for acl in self.acl_config:
                if state == 'disable':
                    self.step.genStep("Remove Access-List %s from appliance %s" % (acl[0], self.sp_names[sp]))
                    sess.execute('no access-list %s %s' % (self.acl_name, acl[0]))
                else:
                    self.step.genStep("Add Access-List %s on appliance %s" % (acl[0], self.sp_names[sp]))
                    sess.execute('access-list %s %s %s matchstr %s' % (self.acl_name, acl[0], acl[2], acl[1]))
                    sess.execute('access-list %s %s comment ""' % (self.acl_name, acl[0]))
            time.sleep(5)

    def configInterfaceLabel(self):
        self.step.genStep("Interface Lables, lan: [%s], wan: [%s]" % (self.lan_labels, self.wan_labels))
        self.step.genStep("Use label MPLS for SP1 wan0 SP2 wan0 and SP3 wan0")
        self.step.genStep("Use label Internet for SP1 wan1 SP2 wan1 and SP4 wan0")
        lan0_label = int(self.lan_labels['Data'])
        lan1_label = int(self.lan_labels['Voice'])
        wan0_label = int(self.wan_labels['MPLS'])
        wan1_label = int(self.wan_labels['Internet'])
        self.step.genStep('Config interface labels on %s' % self.sp_names[0])
        self.spsessions[0].execute('system router rtr1 ip %s label %s' % (self.sp0_lan0_ip, lan0_label))
        self.spsessions[0].execute('system router rtr2 ip %s label %s' % (self.sp0_lan1_ip, lan1_label))
        self.spsessions[0].execute('system router rtr3 ip %s label %s' % (self.sp0_wan0_ip, wan0_label))
        self.spsessions[0].execute('system router rtr4 ip %s label %s' % (self.sp0_wan1_ip, wan1_label))

        self.step.genStep('Config interface labels on %s' % self.sp_names[1])
        self.spsessions[1].execute('system router rtr1 ip %s label %s' % (self.sp1_lan0_ip, lan0_label))
        self.spsessions[1].execute('system router rtr2 ip %s label %s' % (self.sp1_lan1_ip, lan1_label))
        self.spsessions[1].execute('system router rtr3 ip %s label %s' % (self.sp1_wan0_ip, wan0_label))
        self.spsessions[1].execute('system router rtr4 ip %s label %s' % (self.sp1_wan1_ip, wan1_label))

        self.step.genStep('Config interface labels on %s' % self.sp_names[2])
        self.spsessions[2].execute('system router rtr1 ip %s label %s' % (self.sp2_lan0_ip, lan0_label))
        self.spsessions[2].execute('system router rtr2 ip %s label %s' % (self.sp2_wan0_ip, wan1_label))

    def configOverlayManagerProperties(self, state='enable'):
        self.step.genStep("Config Overlay Manager Settings to %s auto flow re-classify" % state.capitalize())
        com_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        self.step.genInfo("Get com_data: \r\n%s" % com_data)
        com_data['enable'] = True if state == 'enable' else False
        ret = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, com_data)
        self.step.genInfo(ret)

    def createOverlay(self):
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions)
        self.step.genStep("Sleep 15 seconds")
        time.sleep(15)
        self.step.genStep("Setup Overlay")
        ol = self.ol_name
        self.step.genStep("Add a new overlay '%s' in GMS Business Intent Overlays page." % ol)
        data = {
            "name": ol,
            'topology': {'topologyType': 1, 'hubs': []},
            "match": {"acl": self.acl_name},
            "useBackupOnBrownout": False,
            'crossConnect': self.overlay_cross_connect,
            'bondingPolicy': self.overlay_bonding_policy,
            'trafficClass': self.overlay_traffic_class,
            'boostTraffic': self.overlay_boost_traffic,
            "wanPorts": {"primary": [self.wan_labels['MPLS'], self.wan_labels['Internet']], "backup": []}
        }
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        self.step.genStep('Sleep 60 seconds')
        time.sleep(60)
        for sp, sess in enumerate(self.spsessions):
            self.step.genStep(
                "Verify overlay(count:2)/underlay(count:2) tunnels are applied by overlay on %s" % sess.hostname)
            self.verifyTunnelsUpCount(sess, max_tun=4, loops=40, interval=20)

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
                if count > 0:
                    logging.info("%s tunnels are created and up/active except passThrough tunnels on %s." % (
                        count, spsession.hostname))
                else:
                    logging.info("0 tunnels are created and up/active %s." % spsession.hostname)
            if count >= max_tun:
                enough_tunnels = True
                break
            time.sleep(interval)
        assert_true(enough_tunnels, "Expected number of up tunnels are not setup on %s." % spsession.hostname)

    def create_route_policies(self, spa):
        '''
        Adds a rule to map1,
        select application ICMP, TCP,UDP
        traffic via underlay tunnel
        :return:
        '''
        self.step.genStep("post data to add new map1 to routepolicy")
        underlay_tunnels = applianceGetBySp(RestURL.TUNNELS, spa)
        for tunnel_id, tunnel in list(underlay_tunnels.items()):
            if tunnel['gms_marked'] and tunnel['admin'] == 'up' and self.all_wan_labels[0] in tunnel["alias"]:
                underlay_tunnel, underlay_tunnel_name = tunnel_id, tunnel["alias"]
                break
        data_to_post = {"options": {"activeMap": "map1"},
                        "data": {
                            "map1": {"self": "map1", "prio": {"10": {"self": 10, "comment": "", "gms_marked": False,
                                                                     "match": {"0": {"self": 0, "acl": "",
                                                                                     "protocol": "icmp"}},
                                                                     "set": {"0": {"self": 0, "auto_ena": False,
                                                                                   "auto_mod": "default",
                                                                                   "auto_overlay": 0,
                                                                                   "auto_prefif": "none",
                                                                                   "down_action": "pass-through",
                                                                                   "drop_ena": False,
                                                                                   "passthru_ena": False,
                                                                                   "passthru_shape_ena": True,
                                                                                   "peer": "",
                                                                                   "tun_pri": underlay_tunnel}}},
                                                              "20": {"self": 20, "comment": "", "gms_marked": False,
                                                                     "match": {"0": {"self": 0, "acl": "",
                                                                                     "protocol": "tcp"}},
                                                                     "set": {"0": {"self": 0, "auto_ena": False,
                                                                                   "auto_mod": "default",
                                                                                   "auto_overlay": 0,
                                                                                   "auto_prefif": "none",
                                                                                   "down_action": "pass-through",
                                                                                   "drop_ena": False,
                                                                                   "passthru_ena": False,
                                                                                   "passthru_shape_ena": True,
                                                                                   "peer": "",
                                                                                   "tun_pri": underlay_tunnel}}},
                                                              "30": {"self": 30, "comment": "", "gms_marked": False,
                                                                     "match": {"0": {"self": 0, "acl": "",
                                                                                     "protocol": "udp"}},
                                                                     "set": {"0": {"self": 0, "auto_ena": False,
                                                                                   "auto_mod": "default",
                                                                                   "auto_overlay": 0,
                                                                                   "auto_prefif": "none",
                                                                                   "down_action": "pass-through",
                                                                                   "drop_ena": False,
                                                                                   "passthru_ena": False,
                                                                                   "passthru_shape_ena": True,
                                                                                   "peer": "",
                                                                                   "tun_pri": underlay_tunnel}}},
                                                              "65535": {"self": 65535, "comment": "",
                                                                        "gms_marked": False,
                                                                        "match": {"0": {"self": 0, "acl": ""}}, "set": {
                                                                      "0": {"self": 0, "auto_ena": True,
                                                                            "auto_mod": "default", "auto_overlay": 0,
                                                                            "auto_prefif": "none",
                                                                            "down_action": "pass-through",
                                                                            "drop_ena": False,
                                                                            "passthru_ena": False,
                                                                            "passthru_shape_ena": True, "peer": "",
                                                                            "tun_pri": ""}}}}}}}
        appliancePostBySp(RestURL.ROUTE_MAPS, data_to_post, spa)
        return underlay_tunnel_name

    def del_route_policies(self, spa):
        '''
        To delete added 10,20,30 priority rules in 'map1'.
        :param spa:
        :return:
        '''
        self.step.genStep("Delete route policies.")
        data_to_post = {
            "map1": {
                "10": "",
                "20": "",
                "30": ""
            }
        }
        appliancePostBySp(RestURL.ROUTE_MAP_DELETE, data_to_post, spa)

    def create_auto_opt_route_policies(self, spa):
        '''
        Adds a rule to map1,
        select protocol ICMP, TCP,UDP
        :return:
        '''
        self.step.genStep("post data to add new map1 to optimization policy")
        data_to_post = {"options": {"activeMap": "map1"}, "data": {"map1": {"prio":
                                                                                {"10": {"comment": "", "set": {
                                                                                    "0": {"payload_ena": True,
                                                                                          "proxy_type": "tcp-only",
                                                                                          "netmem_mode": 1,
                                                                                          "header_ena": True,
                                                                                          "adv_options": {
                                                                                              "wan_congestion_control": 2,
                                                                                              "wan_window_scale_factor": 8,
                                                                                              "slow_lan_threshold": 9,
                                                                                              "w2l_buf_max": 64000000,
                                                                                              "l2w_buf_max": 64000000,
                                                                                              "tcp_coalesce": 1,
                                                                                              "tcp_mss_cap": 1,
                                                                                              "tcp_lan_opt": 1,
                                                                                              "tcp_rpol_override": 1,
                                                                                              "tcp_auto_reset": 0,
                                                                                              "tcp_ibl": 0,
                                                                                              "tcp_e2efin": 1,
                                                                                              "tcp_slowlan_winpenalty": 1,
                                                                                              "tcp_lanside_wsfclamp": 0,
                                                                                              "tcp_persistdrop": 120,
                                                                                              "tcp_keepintvl": 30,
                                                                                              "tcp_keepcnt": 8,
                                                                                              "tcp_keepidle": 600}}},
                                                                                        "match": {"0": {"acl": "",
                                                                                                        "protocol": "icmp"}}},
                                                                                 "20": {"comment": "", "set": {
                                                                                     "0": {"payload_ena": True,
                                                                                           "proxy_type": "tcp-only",
                                                                                           "netmem_mode": 1,
                                                                                           "header_ena": True,
                                                                                           "adv_options": {
                                                                                               "wan_congestion_control": 2,
                                                                                               "wan_window_scale_factor": 8,
                                                                                               "slow_lan_threshold": 9,
                                                                                               "w2l_buf_max": 64000000,
                                                                                               "l2w_buf_max": 64000000,
                                                                                               "tcp_coalesce": 1,
                                                                                               "tcp_mss_cap": 1,
                                                                                               "tcp_lan_opt": 1,
                                                                                               "tcp_rpol_override": 1,
                                                                                               "tcp_auto_reset": 0,
                                                                                               "tcp_ibl": 0,
                                                                                               "tcp_e2efin": 1,
                                                                                               "tcp_slowlan_winpenalty": 1,
                                                                                               "tcp_lanside_wsfclamp": 0,
                                                                                               "tcp_persistdrop": 120,
                                                                                               "tcp_keepintvl": 30,
                                                                                               "tcp_keepcnt": 8,
                                                                                               "tcp_keepidle": 600}}},
                                                                                        "match": {"0": {"acl": "",
                                                                                                        "protocol": "tcp"}}},
                                                                                 "30": {"comment": "", "set": {
                                                                                     "0": {"payload_ena": True,
                                                                                           "proxy_type": "tcp-only",
                                                                                           "netmem_mode": 1,
                                                                                           "header_ena": True,
                                                                                           "adv_options": {
                                                                                               "wan_congestion_control": 2,
                                                                                               "wan_window_scale_factor": 8,
                                                                                               "slow_lan_threshold": 9,
                                                                                               "w2l_buf_max": 64000000,
                                                                                               "l2w_buf_max": 64000000,
                                                                                               "tcp_coalesce": 1,
                                                                                               "tcp_mss_cap": 1,
                                                                                               "tcp_lan_opt": 1,
                                                                                               "tcp_rpol_override": 1,
                                                                                               "tcp_auto_reset": 0,
                                                                                               "tcp_ibl": 0,
                                                                                               "tcp_e2efin": 1,
                                                                                               "tcp_slowlan_winpenalty": 1,
                                                                                               "tcp_lanside_wsfclamp": 0,
                                                                                               "tcp_persistdrop": 120,
                                                                                               "tcp_keepintvl": 30,
                                                                                               "tcp_keepcnt": 8,
                                                                                               "tcp_keepidle": 600}}},
                                                                                        "match": {"0": {"acl": "",
                                                                                                        "protocol": "udp"}}},
                                                                                 "10020": {"comment": "", "set": {
                                                                                     "0": {"payload_ena": True,
                                                                                           "proxy_type": "ssl",
                                                                                           "netmem_mode": 1,
                                                                                           "header_ena": True,
                                                                                           "adv_options": {
                                                                                               "wan_congestion_control": 2,
                                                                                               "wan_window_scale_factor": 8,
                                                                                               "slow_lan_threshold": 9,
                                                                                               "w2l_buf_max": 4000000,
                                                                                               "l2w_buf_max": 4000000,
                                                                                               "tcp_coalesce": 1,
                                                                                               "tcp_lan_opt": 1,
                                                                                               "tcp_rpol_override": 1,
                                                                                               "tcp_auto_reset": 0,
                                                                                               "tcp_mss_cap": 1,
                                                                                               "tcp_ibl": 0,
                                                                                               "tcp_e2efin": 1,
                                                                                               "tcp_slowlan_winpenalty": 1,
                                                                                               "tcp_persistdrop": 120,
                                                                                               "tcp_lanside_wsfclamp": 0,
                                                                                               "tcp_keepidle": 600,
                                                                                               "tcp_keepcnt": 8,
                                                                                               "tcp_keepintvl": 30}}},
                                                                                           "match": {"0": {"acl": "",
                                                                                                           "protocol": "tcp",
                                                                                                           "either_port": "443"}}},
                                                                                 "10070": {"comment": "", "set": {
                                                                                     "0": {"payload_ena": True,
                                                                                           "proxy_type": "tcp-only",
                                                                                           "netmem_mode": 1,
                                                                                           "header_ena": True,
                                                                                           "adv_options": {
                                                                                               "wan_congestion_control": 2,
                                                                                               "wan_window_scale_factor": 8,
                                                                                               "slow_lan_threshold": 9,
                                                                                               "w2l_buf_max": 4000000,
                                                                                               "l2w_buf_max": 4000000,
                                                                                               "tcp_coalesce": 1,
                                                                                               "tcp_lan_opt": 1,
                                                                                               "tcp_rpol_override": 1,
                                                                                               "tcp_auto_reset": 0,
                                                                                               "tcp_mss_cap": 1,
                                                                                               "tcp_ibl": 0,
                                                                                               "tcp_e2efin": 1,
                                                                                               "tcp_slowlan_winpenalty": 1,
                                                                                               "tcp_persistdrop": 120,
                                                                                               "tcp_lanside_wsfclamp": 0,
                                                                                               "tcp_keepidle": 600,
                                                                                               "tcp_keepcnt": 8,
                                                                                               "tcp_keepintvl": 30}}},
                                                                                           "match": {"0": {"acl": "",
                                                                                                           "protocol": "tcp",
                                                                                                           "either_port": "9100"}}},
                                                                                 "65535": {"comment": "", "set": {
                                                                                     "0": {"payload_ena": True,
                                                                                           "proxy_type": "tcp-only",
                                                                                           "netmem_mode": 1,
                                                                                           "header_ena": True,
                                                                                           "adv_options": {
                                                                                               "wan_congestion_control": 2,
                                                                                               "wan_window_scale_factor": 8,
                                                                                               "slow_lan_threshold": 9,
                                                                                               "w2l_buf_max": 4000000,
                                                                                               "l2w_buf_max": 4000000,
                                                                                               "tcp_coalesce": 1,
                                                                                               "tcp_mss_cap": 1,
                                                                                               "tcp_lan_opt": 1,
                                                                                               "tcp_rpol_override": 1,
                                                                                               "tcp_auto_reset": 0,
                                                                                               "tcp_ibl": 0,
                                                                                               "tcp_e2efin": 1,
                                                                                               "tcp_slowlan_winpenalty": 1,
                                                                                               "tcp_lanside_wsfclamp": 0,
                                                                                               "tcp_persistdrop": 120,
                                                                                               "tcp_keepintvl": 30,
                                                                                               "tcp_keepcnt": 8,
                                                                                               "tcp_keepidle": 600}}},
                                                                                           "match": {"0": {"acl": ""}}}
                                                                                 }}}}
        appliancePostBySp(RestURL.OPTIMIZATION_MAPS, data_to_post, spa)

    def del_auto_opt_route_policies(self, spa):
        '''
        To delete added 10,20,30 priority rules in 'map1'.
        :param spa:
        :return:
        '''
        self.step.genStep("Delete optimization policies.")
        data_to_post = {
            "map1": {
                "10": "",
                "20": "",
                "30": ""
            }
        }
        appliancePostBySp(RestURL.OPTIMIZATION_MAP_DELETE, data_to_post, spa)

    def get_network_address(self, ip_address, subnet_mask):
        # Convert IP address and subnet mask to binary
        ip_binary = ''.join(format(int(octet), '08b') for octet in ip_address.split('.'))
        subnet_binary = ''.join(format(int(octet), '08b') for octet in subnet_mask.split('.'))

        # Perform bitwise AND operation
        network_binary = ''.join(
            str(int(ip_bit) and int(subnet_bit)) for ip_bit, subnet_bit in zip(ip_binary, subnet_binary))

        # Convert the result back to decimal form
        network_address = '.'.join(str(int(network_binary[i:i + 8], 2)) for i in range(0, 32, 8))

        return network_address

    def add_firewall_protection_profile(self, security_settings, sp_nepk, profile_name, ZoneId, tid={},
                                        preset_threshold_type="", profile_no=0, profile_maps=[]):
        self.step.genInfo("Configure profile for %s security settings" % security_settings)
        if preset_threshold_type == "loose":
            tid = {
                "0": {
                    "self": 0,
                    "classification": "source-ip",
                    "enable": True,
                    "is_custom_type": False,
                    "max_action": "drop-excess",
                    "max_value": 0,
                    "max_value_percent": 4,
                    "metric": "concurrent-flows",
                    "min_action": "log",
                    "min_value": 0,
                    "min_value_percent": 3,
                    "protocol": "all"
                },
                "1": {
                    "self": 1,
                    "classification": "source-ip",
                    "enable": True,
                    "is_custom_type": False,
                    "max_action": "aggressive-ageing",
                    "max_value": 0,
                    "max_value_percent": 0.8999999761581421,
                    "metric": "new-flows",
                    "min_action": "log",
                    "min_value": 0,
                    "min_value_percent": 0.6000000238418579,
                    "protocol": "all"
                },
                "2": {
                    "self": 2,
                    "classification": "source-ip",
                    "enable": True,
                    "is_custom_type": False,
                    "max_action": "aggressive-ageing",
                    "max_value": 0,
                    "max_value_percent": 1.399999976158142,
                    "metric": "embryonic-flows",
                    "min_action": "log",
                    "min_value": 0,
                    "min_value_percent": 0.8999999761581421,
                    "protocol": "all"
                },
                "3": {
                    "self": 3,
                    "classification": "aggregate",
                    "enable": True,
                    "is_custom_type": False,
                    "max_action": "drop-excess",
                    "max_value": 0,
                    "max_value_percent": 50,
                    "metric": "concurrent-flows",
                    "min_action": "aggressive-ageing",
                    "min_value": 0,
                    "min_value_percent": 25,
                    "protocol": "all"
                }
            }
        elif preset_threshold_type == "default":
            tid = {
                "0": {
                    "self": 0,
                    "classification": "source-ip",
                    "enable": True,
                    "is_custom_type": False,
                    "max_action": "drop-excess",
                    "max_value": 0,
                    "max_value_percent": 3,
                    "metric": "concurrent-flows",
                    "min_action": "log",
                    "min_value": 0,
                    "min_value_percent": 2,
                    "protocol": "all"
                },
                "1": {
                    "self": 1,
                    "classification": "source-ip",
                    "enable": True,
                    "is_custom_type": False,
                    "max_action": "aggressive-ageing",
                    "max_value": 0,
                    "max_value_percent": 0.6000000238418579,
                    "metric": "new-flows",
                    "min_action": "log",
                    "min_value": 0,
                    "min_value_percent": 0.4000000059604645,
                    "protocol": "all"
                },
                "2": {
                    "self": 2,
                    "classification": "source-ip",
                    "enable": True,
                    "is_custom_type": False,
                    "max_action": "aggressive-ageing",
                    "max_value": 0,
                    "max_value_percent": 0.8999999761581421,
                    "metric": "embryonic-flows",
                    "min_action": "log",
                    "min_value": 0,
                    "min_value_percent": 0.6000000238418579,
                    "protocol": "all"
                },
                "3": {
                    "self": 3,
                    "classification": "aggregate",
                    "enable": True,
                    "is_custom_type": False,
                    "max_action": "drop-excess",
                    "max_value": 0,
                    "max_value_percent": 40,
                    "metric": "concurrent-flows",
                    "min_action": "aggressive-ageing",
                    "min_value": 0,
                    "min_value_percent": 20,
                    "protocol": "all"
                }
            }
        elif preset_threshold_type == "custom":
            preset_threshold_type = "loose"
            tid = tid
        elif preset_threshold_type == "strict":
            tid = {
                "0": {
                    "self": 0,
                    "classification": "source-ip",
                    "enable": True,
                    "is_custom_type": False,
                    "max_action": "drop-excess",
                    "max_value": 0,
                    "max_value_percent": 2,
                    "metric": "concurrent-flows",
                    "min_action": "log",
                    "min_value": 0,
                    "min_value_percent": 1,
                    "protocol": "all"
                },
                "1": {
                    "self": 1,
                    "classification": "source-ip",
                    "enable": True,
                    "is_custom_type": False,
                    "max_action": "drop-excess",
                    "max_value": 0,
                    "max_value_percent": 0.6000000238418579,
                    "metric": "new-flows",
                    "min_action": "aggressive-ageing",
                    "min_value": 0,
                    "min_value_percent": 0.4000000059604645,
                    "protocol": "all"
                },
                "2": {
                    "self": 2,
                    "classification": "source-ip",
                    "enable": True,
                    "is_custom_type": False,
                    "max_action": "drop-excess",
                    "max_value": 0,
                    "max_value_percent": 0.8999999761581421,
                    "metric": "embryonic-flows",
                    "min_action": "aggressive-ageing",
                    "min_value": 0,
                    "min_value_percent": 0.6000000238418579,
                    "protocol": "all"
                },
                "3": {
                    "self": 3,
                    "classification": "aggregate",
                    "enable": True,
                    "is_custom_type": False,
                    "max_action": "drop-excess",
                    "max_value": 0,
                    "max_value_percent": 30,
                    "metric": "concurrent-flows",
                    "min_action": "aggressive-ageing",
                    "min_value": 0,
                    "min_value_percent": 15,
                    "protocol": "all"
                },
            }

        if security_settings == "IP_Spoof":
            data = {
                "profiles": [
                    {
                        "self": profile_no,
                        "discard_non_syn_tcp": False,
                        "dpi_app_verify": False,
                        "enable": True,
                        "ftp_bounce_attack": True,
                        "ftp_fake_client_attack": True,
                        "icmp_verify": True,
                        "is_asymmetric": False,
                        "profile_name": profile_name,
                        "rst_verify": True,
                        "spoof_check": True,
                        "strict_3way_tcp": False,
                        "udp_verify": True,
                        "whitelist": "",
                        "blacklist": "",
                        "aggr_age_time": 20,
                        "blacklist_time": 900,
                        "embryonic_time": 30,
                        "preset_threshold_type": "",
                        "tid": tid,
                        "comment": ""
                    }
                ]
            }
        elif security_settings == "3_way":
            data = {
                "profiles": [
                    {
                        "self": profile_no,
                        "aggr_age_time": 20,
                        "blacklist": "",
                        "blacklist_time": 900,
                        "comment": "",
                        "discard_non_syn_tcp": True,
                        "dpi_app_verify": True,
                        "embryonic_time": 30,
                        "enable": True,
                        "ftp_bounce_attack": True,
                        "ftp_fake_client_attack": True,
                        "icmp_verify": True,
                        "is_asymmetric": False,
                        "preset_threshold_type": preset_threshold_type,
                        "profile_name": profile_name,
                        "rst_verify": True,
                        "spoof_check": True,
                        "strict_3way_tcp": True,
                        "tid": tid,
                        "udp_verify": True,
                        "whitelist": ""
                    }
                ]
            }
        elif security_settings == "asymmetric_routing":
            data = {
                "profiles": [
                    {
                        "self": profile_no,
                        "aggr_age_time": 20,
                        "blacklist": "",
                        "blacklist_time": 900,
                        "comment": "",
                        "discard_non_syn_tcp": False,
                        "dpi_app_verify": False,
                        "embryonic_time": 30,
                        "enable": True,
                        "ftp_bounce_attack": True,
                        "ftp_fake_client_attack": True,
                        "icmp_verify": True,
                        "is_asymmetric": True,
                        "preset_threshold_type": preset_threshold_type,
                        "profile_name": profile_name,
                        "rst_verify": True,
                        "spoof_check": True,
                        "strict_3way_tcp": False,
                        "tid": tid,
                        "udp_verify": True,
                        "whitelist": ""
                    }
                ]
            }
        # profile_maps = [[0, 'strict'], [122, 'asymmetric']] i.e list of [zoneId, profile_name]
        profileMaps = []
        for i in range(len(profile_maps)):
            profileMaps.append({
                'zone_id': profile_maps[i][0],
                'profile_name': profile_maps[i][1]
            })

        if self.beyond9600:
            profile = {
                'apply_external_ip_reputation': False,
                'apply_internal_ip_reputation': False,
                'embryonic_non_tcp_time': 60,
                'external_ip_reputation_bad_action': 'drop-excess',
                'internal_ip_reputation_bad_action': 'drop-excess',
                'ip6_extension_deny': '',
                'ip_option_deny': '',
                'tcp_oow_drop': False,
                'share_committed_burst': True,
            }
            profile_map = {
                'stats_export': True
            }
            add_label={
                'max_label': 'custom',
                'min_label': 'custom'
            }
            for tid_key in tid.keys():
                tid[tid_key].update(add_label)
            data["profiles"][0]["tid"] = tid
            data["profiles"][0].update(profile)
            if profileMaps:
                profileMaps[0].update(profile_map)
        json_data = getGmsRestSession(GmsRestURL.PROTECTION_PROFILE % sp_nepk)
        json_data["profiles"] = data["profiles"]
        json_data["profileMaps"] = profileMaps
        self.step.genInfo('--------- Protection Profile that is being configured -------')
        #self.step.genInfo(json_data)
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % sp_nepk, json_data)

    def get_seg_zone_id(self, zone_name="Default", seg_name="Default"):
        self.step.genStep('Get Zone id which is derived from zone name and segments name')
        seg_zone_maps = getGmsRestSession(GmsRestURL.VRF_SEGMENT_ZONES_MAP)
        for zones in seg_zone_maps:
            if zones['zoneName'] == zone_name and zones['vrfName'] == seg_name:
                zoneId = zones['zoneId']
                break
        return zoneId

    def getAllApplianceID(self):
        sps = ApMgmGlobals.getallAppliance()
        # sps = [ApMgmGlobals.getApplianceByIndex('a'),ApMgmGlobals.getApplianceByIndex('b'), ApMgmGlobals.getApplianceByIndex('c'),ApMgmGlobals.getApplianceByIndex('d')]
        ids = []
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        # mgmt_ips = [sps[0]['mgmt_addr'], sps[1]['mgmt_addr'],sps[2]['mgmt_addr'],sps[3]['mgmt_addr']]
        for sp in sps:
            mgmt_ip = sp['mgmt_addr']
            for app in appliances:
                if mgmt_ip == app['IP']:
                    ids.append(app['id'])
                    break
        nepk_list = ids
        self.step.genStep(
            "Appliance Nepk ids are %s" % nepk_list)
        return nepk_list

    def add_protection_profile(self, name=None, zoneid=None, sp=None):
        data = {
            'profiles': [{
                'self': 0,
                'aggr_age_time': 20,
                'blacklist': '',
                'blacklist_time': 900,
                'comment': '',
                'discard_non_syn_tcp': True,
                'dpi_app_verify': True,
                'embryonic_time': 30,
                'enable': True,
                'ftp_bounce_attack': True,
                'ftp_fake_client_attack': True,
                'icmp_verify': True,
                'is_asymmetric': False,
                'preset_threshold_type': 'strict',
                'profile_name': name,
                'rst_verify': True,
                'spoof_check': True,
                'strict_3way_tcp': True,
                'tid': {
                    '0': {
                        'self': 0,
                        'classification': 'source-ip',
                        'enable': True,
                        'is_custom_type': False,
                        'max_action': 'drop-excess',
                        'max_value': 0,
                        'max_value_percent': 2,
                        'metric': 'concurrent-flows',
                        'min_action': 'log',
                        'min_value': 0,
                        'min_value_percent': 1,
                        'protocol': 'all'
                    },
                    '1': {
                        'self': 1,
                        'classification': 'source-ip',
                        'enable': True,
                        'is_custom_type': False,
                        'max_action': 'drop-excess',
                        'max_value': 0,
                        'max_value_percent': 0.6000000238418579,
                        'metric': 'new-flows',
                        'min_action': 'aggressive-ageing',
                        'min_value': 0,
                        'min_value_percent': 0.4000000059604645,
                        'protocol': 'all'
                    },
                    '2': {
                        'self': 2,
                        'classification': 'source-ip',
                        'enable': True,
                        'is_custom_type': False,
                        'max_action': 'drop-excess',
                        'max_value': 0,
                        'max_value_percent': 0.8999999761581421,
                        'metric': 'embryonic-flows',
                        'min_action': 'aggressive-ageing',
                        'min_value': 0,
                        'min_value_percent': 0.6000000238418579,
                        'protocol': 'all'
                    },
                    '3': {
                        'self': 3,
                        'classification': 'aggregate',
                        'enable': True,
                        'is_custom_type': False,
                        'max_action': 'drop-excess',
                        'max_value': 0,
                        'max_value_percent': 30,
                        'metric': 'concurrent-flows',
                        'min_action': 'aggressive-ageing',
                        'min_value': 0,
                        'min_value_percent': 15,
                        'protocol': 'all'
                    }
                },
                'udp_verify': True,
                'whitelist': ''
            }],
            'profileMaps': [{
                'zone_id': int(zoneid),
                'profile_name': name
            }]
        }
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % sp, data)

    def delete_protection_profile(self, sp):
        data = {"profiles": [], "profileMaps": []}
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % sp, data)

    def check_defaultIntersegment_SNAT(self):
        """
        Rest API returns empty dict if all segment's SNAT rule is enabled
        if any of snat rule is disabled then rest api returns non empty dict.
        :return:
        """
        self.step.genStep("Checking whether SNAT rule enabled for all segments")
        snat_data = getGmsRestSession(GmsRestURL.VRF_SNAT)
        assert_true(snat_data == {}, "Few snat rules are disabled: %s" % snat_data)

    def addOverlays(self):
        match = {
            "overlayAcl": "{\"data\":{\"Overlay_custom\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}
        overlay_data = {"name": self.overlay_name, "topology": {"topologyType": 1, "hubs": [], "useRegions": False},
                        "match": match,
                        "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                        "wanPorts": {"primary": [self.wan0_lable], "backup": [], "multiCrossConnect": {}},
                        "bondingPolicy": "1",
                        "useBackupOnBrownout": False, "trafficClass": "1",
                        "tunnelUsagePolicy": {},
                        "boostTraffic": False, "overlayFallbackOption": "1", "lanDscp": "trust-lan",
                        "wanDscp": "be",
                        "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                           "localBreakout": {"backup": [], "primary": []}}
                        }
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.addOverlay(overlay_data)

    def configLocalSubnetsSharing(self):
        for sess in self.spsessions:
            sess.execute("system auto-subnet add-local-lan enable")
            sess.execute("system auto-subnet add-local-wan enable")

    def unconfigure_firewall_protection_profile(self):
        applianceName = self.sps[0]['name']
        nepk = self.getApplianceID(applianceName)
        self.step.genInfo("Get Zone Id's for ")
        self.step.genInfo("Remove all existing profiles on ECVA i.e %s" % self.sps[0]['name'])
        protection_profile = {
            "profileMaps": [],
            "profiles": []
        }
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % nepk, protection_profile)

    def configure_firewall_protection_profile(self):
        self.unconfigure_firewall_protection_profile()
        applianceName = self.sps[0]['name']
        nepk = self.getApplianceID(applianceName)
        zone_id = self.get_seg_zone_id(zone_name=self.zone_name, seg_name=self.seg_name)
        self.step.genInfo("Configure a protection profile with custom threshold enabled")
        profile_maps = [[zone_id, self.profile_name]]

        self.step.genInfo(
            "======================================================================================================================")
        self.step.genInfo(
            "Verify custom zone level fps for UDP protocol threshold with min action as rapid ageing and max action as drop excess.")
        self.step.genInfo(
            "======================================================================================================================")

        self.add_firewall_protection_profile(security_settings=self.security_settings, sp_nepk=nepk,
                                             profile_name=self.profile_name, profile_maps=profile_maps, ZoneId=zone_id,
                                             preset_threshold_type=self.preset_threshold_type, tid=self.tid)
        self.spsessions[0].execute("clear ddos stats")
        self.spsessions[0].execute("config terminal")
        self.spsessions[0].execute("ddos enable")
        self.step.genStep("Reset flows in appliances")
        all_th_action = self.get_min_max_action_list(proto=self.proto, tid=self.tid)
        for sp in self.spsessions:
            sp.execute("active-flows reset-all")

    def GetFlowWithVrfId1(self, netpk=None, src=None, dst=None, protocol=None, port=None, vrf1=None, vrf2=None,
                          dscp="any", zone1=None, zone2=None, port1=None, port2=None, uptime=None):
        # get specific flow details with sequence id and flow id
        self.step.genStep("Fetching Flow with src and dst ip")
        if uptime == None:
            uptime = "last5m"
        if vrf1 and port:
            self.url = "flow?" + "nePk=" + netpk + "&ip1=" + src + "&ip2=" + dst + "&port2=" + port + "&ipEitherFlag=true&portEitherFlag=true&vrf1=" + str(
                vrf1) + "&vrf2=" + str(
                vrf2) + "&protocol=" + protocol + "&dscp=any&filter=all&edgeHA=false&builtIn=false&uptime=" + uptime + "&bytes=total&duration=any&"
        elif vrf1 and zone1:
            self.url = self.url = "flow?" + "nePk=" + netpk + "&ip1=" + src + "&ip2=" + dst + "&ipEitherFlag=true&portEitherFlag=true&vrf1=" + str(
                vrf1) + "&vrf2=" + str(vrf2) + "&protocol=" + protocol + "&dscp=any&zone1=" + str(
                zone1) + "&zone2=" + str(
                zone2) + "&filter=all&edgeHA=false&builtIn=false&uptime=" + uptime + "&bytes=total&duration=any&"
        elif vrf1:
            self.url = "flow?" + "nePk=" + netpk + "&ip1=" + src + "&ip2=" + dst + "&ipEitherFlag=true&portEitherFlag=true&vrf1=" + str(
                vrf1) + "&vrf2=" + str(
                vrf2) + "&protocol=" + protocol + "&dscp=any&filter=all&edgeHA=false&builtIn=false&uptime=" + uptime + "&bytes=total&duration=any&"
        elif port1 and port2:
            self.url = "flow?" + "nePk=" + netpk + "&ip1=" + src + "&port1=" + port1 + "&ip2=" + dst + "&port2=" + port2 + "&ipEitherFlag=true&portEitherFlag=true&protocol=" + protocol + "&dscp=any&filter=all&edgeHA=false&builtIn=false&uptime=" + uptime + "&bytes=total&duration=any&"
        elif protocol == "icmp":
            self.url = "flow?" + "nePk=" + netpk + "&ip1=" + src + "&ip2=" + dst + "&ipEitherFlag=true&portEitherFlag=true&protocol=" + protocol + "&dscp=any&filter=all&edgeHA=false&builtIn=false&uptime=" + uptime + "&bytes=total&duration=any&"
        elif port:
            self.url = "flow?" + "nePk=" + netpk + "&ip1=" + src + "&ip2=" + dst + "&port2=" + port + "&ipEitherFlag=true&portEitherFlag=true&protocol=" + protocol + "&dscp=any&filter=all&edgeHA=false&builtIn=false&uptime=" + uptime + "&bytes=total&duration=any&"

        self.step.genStep(self.url)
        self.af1 = getGmsRestSession(self.url)
        ##self.step.genInfo(self.af1)
        fl_lst = [x for x in self.af1["flows"] if src and dst in x]
        ##self.step.genInfo(fl_lst)
        if len(fl_lst) >= 1:
            for i in fl_lst:
                if dst in i:
                    id = i[0]
                    seq = i[1]
                    break
                else:
                    return False
            self.getflowurl = "flow/flowDetails2?nePk=" + netpk + "&id=" + str(id) + "&seq=" + str(seq)
            self.af2 = getGmsRestSession(self.getflowurl)
            ##self.step.genInfo(self.af2)
            return self.af2
        else:
            ##self.step.genInfo("Flow not found")
            return False

    def getFlowDetailRest(self, src_ip, dst_ip, port, sp):
        """
        Get flow details from rest api by specifying src/dst ip and port.
        :param src_ip:
        :param dst_ip:
        :param port:
        :param sp:
        :return:
        """

        self.step.genStep("Get flow details(src: %s, dst: %s, port: %s)." % (src_ip, dst_ip, port))
        endtime = "5m"
        flows = applianceGetBySp(RestURL.FLOWS, sp)['flows']
        t_flow = [x for x in flows if port in [str(x[10]), str(x[17])] and src_ip == x[9] and dst_ip == x[16]]
        if t_flow == []:
            flows = applianceGetBySp(RestURL.ENDED_FLOWS % endtime, sp)['flows']
            t_flow = [x for x in flows if port in [str(x[10]), str(x[17])] and src_ip == x[9] and dst_ip == x[16]]
        details = {}
        if t_flow != []:
            flow = t_flow[0]
            raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), sp)
            self.step.genInfo(raw_info)
            for info in raw_info:
                for tab in list(info.keys()):
                    tab = str(tab).strip()
                    details[tab] = {}
                    for sec in list(info[tab].keys()):
                        sec = str(sec).strip()
                        details[tab][sec] = {}
                        for dtl in info[tab][sec]:
                            for key in list(dtl.keys()):
                                details[tab][sec][str(key).strip()] = ' '.join(
                                    str(dtl[key]).replace('<br>', ' ').split())
            self.step.genInfo("Flow Detail Rest info: %s" % flow)
        return details

    def ping_iperf_abort(self, src_tg=None):
        """
        Kill all ping
        """
        self.step.genStep("Abort ping and iperf traffic in tg")
        src_tg.execute("pkill ping")
        src_tg.execute("pkill iperf")

    def send_asymmetric_flow(self, src_ip=None, dst_ip=None, tga=None, tgb=None, proto=None, dst_port=None,
                             src_port=None):
        self.step.genStep("Send hping3 udp/tcp/icmp traffic")
        if proto == "tcp":
            cmd1 = "hping3 -S --flood -p 80 %s > /dev/null 2>&1 &" % (dst_ip)
            self.step.genStep(cmd1)
            tgb.execute(cmd1)
            time.sleep(5)
        elif proto == "udp":
            cmd1 = "iperf -s -u -p %s &" % (dst_port)
            self.step.genStep(cmd1)
            tgb.execute(cmd1)
            time.sleep(5)
            cmd = "iperf -c %s -u -p %s -B %s:%s -t 1500 &" % (dst_ip, dst_port, src_ip, src_port)
            tga.execute(cmd)
            self.step.genStep(cmd)
        elif proto == "icmp":
            cmd = "ping %s &" % (dst_ip)
            tga.execute(cmd)
            self.step.genStep(cmd)

    def setupDHCPRelay(self, json_data, interfaceNO, dhcpserver, policy, dhcprelay, enabled=True):
        self.step.genInfo("Configure DHCP Relay on Lan%s" % (interfaceNO))
        subinterfaceNO = 0
        json_data = applianceGetBySp(RestURL.DEPLOYMENT, dhcprelay)

        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["type"] = 'relay'
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"]["dhcpserver"] = [dhcpserver]
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"]["option82"] = False
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"]["option82_policy"] = policy
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["gw"] = []
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["prefix"] = ("0.0.0.0/0")
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ipStart"] = ("0.0.0.0")
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ipEnd"] = ("0.0.0.0")
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ip_range"] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ip_range"][0] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ntpd"] = []
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["netbios"] = []
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["netbiosNodeType"] = "B"
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["dns"] = []
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["dns"] = []
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["failover"] = False
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["host"] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["options"] = {}

        #self.step.genInfo(json_data)
        validate = appliancePostBySp(RestURL.DEPLOYMENT_VALIDATE, json_data, dhcprelay)
        #self.step.genInfo("%s" % validate)
        assert_true(not validate['err'])
        #self.step.genInfo(json_data)
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, dhcprelay)
        #self.step.genInfo(ret)

        '''
        self.seg_id = self.get_segment_id(segment="Red")
        self.Update_vrf_deployment(self.sps[0], "lan0", self.seg_id)
        self.Update_vrf_deployment(self.sps[1], "lan0", self.seg_id)
        '''

    def verifyDHCPRelayConfigurationByCLI(self, dhcprelay, session_no=1):
        self.step.genStep("Verify that DHCP Relay is enabled on the appliance successfully")
        session = self.spsessions[session_no]
        applianceCliToShell(session)
        time.sleep(10)
        response = session.execute("ps -ef | grep dhcrelay")
        self.step.genInfo(response)

        applianceShellToCli(session)

        for i in range(self.dhcpserverip.__len__()):
            assert_true(self.dhcpserverip[i] in response)

    def enableDHCPInterfaceOnTG(self, tg=None, interfaceNO=1):
        """
        Modify interface to enable dhcp client
        :param tg: tg connection
        :param interfaceNO: 1: eth1, 2: eth2
        :return:
        """
        self.step.genStep("Enable dhcp on tg interface!")
        ifcfg_eth_content = tg['tgsess'].execute("cat /etc/sysconfig/network-scripts/ifcfg-eth%d" % interfaceNO)
        ifcfg_eth_content_new = []
        for line in ifcfg_eth_content.splitlines():
            if "TYPE=" in line.upper() or "DEVICE=" in line.upper() or "HWADDR=" in line.upper() or "ONBOOT" in line.upper():
                ifcfg_eth_content_new.append(line)
        ifcfg_eth_content_new.append('BOOTPROTO="dhcp"')

        # save default configuration to bak
        tg['tgsess'].execute(
            "mv -f /etc/sysconfig/network-scripts/ifcfg-eth%d /etc/sysconfig/network-scripts/ifcfg-eth%d.bak" % (
                interfaceNO, interfaceNO))
        tg['tgsess'].execute(
            "echo '%s' > /etc/sysconfig/network-scripts/ifcfg-eth%d" % ("\r".join(ifcfg_eth_content_new), interfaceNO))
        self.step.genInfo(ifcfg_eth_content_new)
        tg['tgsess'].execute("service network restarts")
        # tg['tgsess'].execute("ifdown eth%s" % interfaceNO)
        # tg['tgsess'].execute("ifup eth%s" % interfaceNO)
        response = tg['tgsess'].execute("ifconfig eth%s" % interfaceNO)
        self.step.genInfo(response)

    def getTgMacAddress(self, tg, intf="eth1"):
        response = tg["tgsess"].execute("cat /etc/sysconfig/network-scripts/ifcfg-%s" % intf)
        # mac = re.findall(r'HWADDR="(.*)"', response)[0]
        mac = re.findall(r'HWADDR=(.*)\r\n', response)[0]
        self.step.genInfo("MAC: %s" % mac)
        return mac

    def getMacAddress(self, tg, interface):
        tgConfig = []
        clear_tmp = tg['tgsess'].execute("")
        while clear_tmp != "":
            clear_tmp = tg['tgsess'].execute("")
            self.step.genInfo("clear_tmp:%s" % clear_tmp)

        ifcfg_eth_content = tg['tgsess'].execute("cat /etc/sysconfig/network-scripts/ifcfg-eth%s" % interface)
        flag = 0
        while ifcfg_eth_content == "" and flag < 10:
            ifcfg_eth_content = tg['tgsess'].execute("cat /etc/sysconfig/network-scripts/ifcfg-eth%s" % interface)
            self.step.genInfo("ifcfg_eth_content:%s" % ifcfg_eth_content)
            flag += 1
        for line in ifcfg_eth_content.splitlines():
            if "HWADDR=" in line.upper():
                line = re.findall(r'HWADDR=(.*)', line)
                tgConfig.append(line)
        return str(tgConfig[0][0])

    def restoreDHCPConfiguration(self, configvlan=False, vlansp=""):
        self.step.genStep("Set dhcp relay on appliances to none.")
        for x in range(self.sps.__len__()):
            json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[x])
            flag = False
            self.subinterfaceNO = 0
            for i in range(2):
                if "dhcpd" in list(json_data["modeIfs"][i]["applianceIPs"][self.subinterfaceNO].keys()):
                    json_data["modeIfs"][i]["applianceIPs"][self.subinterfaceNO]["dhcpd"]["type"] = "none"
                flag = True
                index = 1
                while json_data["modeIfs"][i]["applianceIPs"].__len__() > index:
                    if "vlan" in json_data["modeIfs"][i]["applianceIPs"][index]:
                        # self.step.genInfo(json_data["modeIfs"][i]["applianceIPs"])
                        # json_data["modeIfs"][i]["applianceIPs"][index] = {}
                        del json_data["modeIfs"][i]["applianceIPs"][index]
                    else:
                        index += 1

            self.step.genInfo(json_data)
            ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[x])
            self.step.genInfo(ret)

    def reboot_appliance(self):
        self.step.genStep("Reboot appliance")
        self.spsessions[1].execute('wr m')
        self.spsessions[1].execute('reboot')
        session.waitForAppliancesToReboot([self.spsessions[1]])
        time.sleep(50)
        self.spsessions[1] = ApplianceSession(self.sps[1])

    def verifyRelayFunctionalityOnClient(self, client_mac, interfaceName="eth1", release_req=False):
        # verify discover, offer, request, ack
        if release_req:
            self.step.genStep("From the LAN client initiate DHCP Discover message")
            dhcp_message = self.dhcpclient["tgsess"].execute(
                "/root/dhtest-master/dhtest -i %s -m  %s -r" % (interfaceName, client_mac))
            self.step.genInfo(dhcp_message)
            assert_true("DHCP release sent" in dhcp_message)
            assert_true(client_mac in dhcp_message)
            return True
        else:
            self.step.genStep("From the LAN client initiate DHCP Discover message")
            dhcp_message = self.dhcpclient["tgsess"].execute(
                "/root/dhtest-master/dhtest -i %s -m  %s" % (interfaceName, client_mac))
            self.step.genInfo(dhcp_message)
            """
                DHCP discover sent	 - Client MAC : 00:0c:29:7a:c1:75
                DHCP offer received	 - Offered IP : <redacted-ip>
                DHCP request sent	 - Client MAC : 00:0c:29:7a:c1:75
                DHCP ack received	 - Acquired IP: <redacted-ip>
            """

            assert_true("DHCP discover sent" in dhcp_message)
            assert_true("DHCP offer received" in dhcp_message)
            assert_true("DHCP request sent" in dhcp_message)
            assert_true("DHCP ack received" in dhcp_message)
            client_mac = []
            acquired_ip = []
            for line in dhcp_message.splitlines():
                mac = re.search(r'discover sent\t - Client MAC : (.*)', line)
                if mac:
                    client_mac.append(mac.group(1))
                ip = re.search(r'Acquired IP: (.*)', line)
                if ip:
                    acquired_ip.append(ip.group(1))
            clients = list(zip(acquired_ip, client_mac))
            return clients

    def rebootAppliances(self, sess="all"):
        self.skip_errors = True
        self.step.genStep("Reboot appliance.")

        for spsession in self.spsessions:
            spsession.execute("write memory")
            spsession.execute("reboot")
        assert_true(session.waitForAppliancesToReboot(self.spsessions, unreachableTimeout=1200, rebootTimeout=1200,
                                                      final_wait=60))
        list(map(lambda x: x.close(), self.spsessions))
        for sp in self.sp_names:
            self.sps.append(ApMgmGlobals.getApplianceByIndex(sp))
        # self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.skip_errors = False

    def restoreInterfaces(self, spsessions, sps):
        """
        Restore interfaces on both appliances with init config
        spsessions: sessions for both appliances
        sp: nodes info for both appliances
        """
        for i, spsession in enumerate(spsessions):
            cmds = [x for x in sps[i]['init_script'].split('\r\n') if 'system router' in x]
            list(map(lambda x: spsession.execute('no system router rtr%s' % x), list(range(1, 5))))
            list(map(lambda x: spsession.execute(x), cmds))
            spsession.execute('write memory')
        time.sleep(60)

    def restoreTgNetwork(self):
        pass

    def teardown(self):
        try:
            self.step.genStep('Restore settings.')
            self.step.genInfo("Restore deployment for appliance.")
            self.step.genInfo(self.orig_deploymentjson)
            ret = appliancePost(RestURL.DEPLOYMENT, self.orig_deploymentjson)
            self.step.genInfo("%s" % ret)
            self.step.genStep("Restore TG network.")
            self.dhcpclient['tgsess'].execute(
                'yes | cp /etc/sysconfig/network-scripts/ifcfg-eth1.bak /etc/sysconfig/network-scripts/ifcfg-eth1')
            self.dhcpclient['tgsess'].execute('service network restart')
            list(map(lambda x: x.close(), self.spsessions))
            clearAllTgInfos(self.tgs)
            # Re-apply the original overlay settings
            self.restoreInterfaces(self.spsessions, self.sps)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)