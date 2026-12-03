import lab_credentials
import logging
import time

from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
from scapy.all import *
import string
asciiAndNumbers = string.ascii_letters + string.digits
import ipaddress



class SystemVxoaAddos(SystemVxoaVRFTemp, FlowsHelpers):
    """
    ADDOS temp file
    author: gboga
    """

    def init(self):
        pass

    def setUp(self):
        self.vrf_init()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.default_segment = self.drive_data['all_segments'][0]
        self.red_segment = self.drive_data['all_segments'][1]
        self.blue_segment = self.drive_data['all_segments'][2]
        self.beyond9600 = compareApplianceVersion(self.allspsessions[0], (lab_credentials.get('ip_0444')))

    def enable_baseline_learning(self, sps):
        self.step.genInfo("enabling Baseline learning on appliances")

        for spsession in sps:
            self.step.genInfo("enabling Baseline learning on appliance")
            spsession.execute('ddos baseline-learning enable')
            time.sleep(2)
            self.step.genInfo("verifying baseline-learning status in appliances")
            status=spsession.execute('show ddos baseline-learning all')
            if "enabled" in status:
                return True
            else:
                logger.info("baseline-learning not enabled")
                return False

    def disable_baseline_learning(self, sps):
        self.step.genInfo("disabling baseline-learning on appliances")
        for spsession in sps:
            self.step.genInfo("disable baseline-learning on appliance")
            spsession.execute('no ddos baseline-learning enable')
            time.sleep(2)
            self.step.genInfo("verifying baseline-learning status in appliances")
            status=spsession.execute('show ddos baseline-learning all')
            if "disabled" in status:
                return True
            else:
                logger.info("baseline-learning not disabled")
                return False

    def create_zones(self, zone_names=[]):

        n_zones = {}
        next_id = getGmsRestSession(GmsRestURL.ZONES_NEXT_ID)['nextId']
        for zone in zone_names:
            n_zones[str(next_id)] = {'name': zone}
            next_id += 1

        postGmsRestSession(GmsRestURL.ZONES, n_zones)
        time.sleep(60)


    def config_baseline_settings(self, sps, training_period, stats_interval, baseline_cycle_interval, addos_peak_file_interval):

        self.step.genInfo("config baseline-settings on appliances and verify it")
        for spsession in sps:
            spsession.execute("tunbug -t 7 g f y %s %s %s %s" % (training_period, stats_interval, baseline_cycle_interval, addos_peak_file_interval))
            self.step.genInfo("verify configured baseline settings data")
            applianceCliToShell(spsession)
            res = spsession.execute("cat /tmp/addos_debug")
            assert_true(str(training_period) in res)
            assert_true(str(baseline_cycle_interval) in res)
            assert_true(str(addos_peak_file_interval) in res)
            applianceShellToCli(spsession)


    def enableAdvanceStatsCollection(self):
        """
        Enable advance stats collection

        """
        self.step.genInfo("Enable advance stats collection")
        resp = postGmsRestSession(GmsRestURL.STATS_COLLECTOR_ENABLE_ADVANCE, '')
        return resp

    def disableLegacyStatsCollection(self):
        """
        Disable legacy stats collection

        """
        self.step.genInfo("Disable legacy stats collection")
        resp = postGmsRestSession(GmsRestURL.STATS_COLLECTOR_DISABLE_LEGACY, "")
        return resp

    def getStatsCollectionMigrationStatus(self):
        """
        Get migration status

        """
        self.step.genInfo("Get migration status")
        resp = getGmsRestSession(GmsRestURL.STATS_COLLECTOR_MIGRATION_STATUS)
        return resp

    def getStatsCollectionStatus(self):
        """
        Get migration status

        """
        self.step.genInfo("Get stats collector status")
        resp = getGmsRestSession(GmsRestURL.STATS_COLLECTOR_STATUS)
        return resp

    def add_firewall_protection_profile(self, sp_nepk, profiles, profile_maps, iir=[], addos_settings=[]):

        if not addos_settings:
            addos_settings = {
                "baseline": {
                    "baseline_cycle_interval": 8,
                    "baseline_min_max_delta": 90,
                    "enable": 1,
                    "method_type": "percentile",
                    "method_value": 95,
                    "training_period": 14,
                    "training_period_done": True,
                    "training_period_etime": 1714038961,
                    "training_period_stime": 0
                },
                "smart_burst": {
                    "baseline_percent_headroom": 20,
                    "enable": True,
                    "excess_burst_credit_period": 30,
                    "min_reserve_capacity_limit_percent": 20,
                    "per_source_bc_limit_percent": 50,
                    "reserve_capacity_distribution": "equal",
                    "tcp_inactive_timeout": 300
                }
            }

        profile_data = {}
        profile_data["profiles"] = profiles
        profile_data["profileMaps"] = profile_maps
        profile_data["addos_settings"] = addos_settings

        profile_data["internal_ip_reputation"] = iir
        self.step.genInfo('--------- Protection Profile that is being configured -------')
        self.step.genInfo(profile_data)
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % sp_nepk, profile_data)

    def get_seg_zone_id(self,zone_name = "Default", seg_name = "Default"):
        self.step.genStep('Get Zone id which is derived from zone name and segments name')
        seg_zone_maps= getGmsRestSession(GmsRestURL.VRF_SEGMENT_ZONES_MAP)
        for zones in seg_zone_maps:
            if zones['zoneName'] == zone_name and zones['vrfName'] == seg_name:
                zoneId = zones['zoneId']
                break
        return zoneId

    def getAllApplianceID(self):

        sps= ApMgmGlobals.getallAppliance()
        #sps = [ApMgmGlobals.getApplianceByIndex('a'),ApMgmGlobals.getApplianceByIndex('b'), ApMgmGlobals.getApplianceByIndex('c'),ApMgmGlobals.getApplianceByIndex('d')]
        ids = []
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        #mgmt_ips = [sps[0]['mgmt_addr'], sps[1]['mgmt_addr'],sps[2]['mgmt_addr'],sps[3]['mgmt_addr']]
        for sp in sps:
            mgmt_ip = sp['mgmt_addr']
            for app in appliances:
                if mgmt_ip == app['IP']:
                    ids.append(app['id'])
                    break
        nepk_list = ids
        self.step.genStep("Appliance Nepk ids are %s"%nepk_list)
        return nepk_list

    def send_ping_or_tcp_or_udp(self,src_ip=None,dst_ip=None,tg=None,proto='tcp',dst_port='80',t_type='flood',src_port=None,err_code='unknown',bi_dir=False,dst_tg='', usec=100, count=20):
        self.step.genStep("Send ping/tcp/udp traffic")
        tg.execute('pkill hping3')
        time.sleep(5)
        if t_type == "ip_spoof":
            cmd = "hping3 -c 30 -a %s %s -1 &"%(src_ip,dst_ip)
            tg.execute(cmd)
        elif t_type == "flood":
            if proto == 'tcp':
                cmd = "hping3 -S %s -a %s -p %s  -i u%s  &" % (dst_ip, src_ip, dst_port, usec)
                tg.execute(cmd)
            elif proto == "udp":
                # tg.execute('pkill hping3')
                # time.sleep(10)
                cmd = "hping3 %s -i u%s -2 -p %s &" % (dst_ip, usec, dst_port)
                tg.execute(cmd)
            elif proto == "icmp":
                for i in range(0, count):
                    dst_ip = ipaddress.ip_address(dst_ip) + 1
                    print(dst_ip)
                    cmd = "hping3 %s -i u%s -1 &" % (dst_ip, usec)
                    tg.execute(cmd)
            elif proto == "icmp_scapy":
                self.step.genStep("Sending ICMP 10k traffic using scapy")
                cmd = "nohup python3 icmp_10k_flows.py &"
                tg.execute(cmd)
            elif proto == "ip":
                for i in range(0, count):
                    dst_ip = ipaddress.ip_address(dst_ip) + 1
                    print(dst_ip)
                    cmd = "hping3 -i u%s --rawip --ipproto 2 %s --faster &" % (usec, dst_ip)
                    tg.execute(cmd)
            elif proto == "gre":
                self.step.genStep("Sending GRE 10k traffic using scapy")
                cmd = "nohup python3 gre_10k_flows.py &"
                tg.execute(cmd)
        elif t_type == "stateful_icmp":
            if err_code == "destination_unreachable":
                cmd = "hping3 --icmptype 3 --icmpcode 0 %s &"%dst_ip
            elif err_code == "protocol_unreachable":
                cmd = "hping3 --icmptype 3 --icmpcode 2 %s &"%dst_ip
            elif err_code == "port_unreachable":
                cmd = "hping3 --icmptype 3 --icmpcode 3 %s &"%dst_ip
            elif err_code == "fragmentation_needed":
                cmd = "hping3 --icmptype 3 --icmpcode 4 %s &"%dst_ip
            elif err_code == "til_exceeded":
                cmd = "nping --icmp --icmp-type 11 --icmp-code 0 %s" % dst_ip
            elif err_code == "redirect":
                cmd = "nping --icmp --icmp-type 5 --icmp-code 0 %s" % dst_ip
            elif err_code == "parameter_problem":
                cmd = "nping --icmp --icmp-type 12 --icmp-code 2 %s" % dst_ip
            elif err_code == "router_adverstisement":
                cmd = "nping --icmp --icmp-type 9 --icmp-code 0 %s" % dst_ip
            elif err_code == "router_solicitation":
                cmd = "nping --icmp --icmp-type 10 --icmp-code 0 %s" % dst_ip
            elif err_code == "unknown":
                cmd = "nping --icmp --icmp-type 43 --icmp-code 1 %s" % dst_ip
            tg.execute(cmd)
            time.sleep(10)
            tg.execute('pkill hping3')
        elif t_type == "stateful_udp":
            dst_tg.execute('pkill iperf3')
            time.sleep(3)
            dst_tg.execute('iperf3 -s -p %s &'%dst_port)
            time.sleep(3)
            tg.execute('pkill iperf3')
            if bi_dir:
                cmd=('iperf3 -p 1200 -c ' + lab_credentials.get('ip_1344') + ' -u --bidir -i 10')
            else:
                cmd=('iperf3 -p 1200 -c ' + lab_credentials.get('ip_1344') + ' -u -i 10')
            tg.execute(cmd)
        elif t_type == "single":
            if proto == "icmp":
                cmd = "hping3 %s -1 &" % (dst_ip)
                tg.execute(cmd)
            if proto == "tcp":
                cmd = "hping3 -S %s -a %s -p %s &" % (dst_ip, src_ip, dst_port)
                tg.execute(cmd)
            if proto == "udp":
                cmd = "hping3 %s -2 -p %s &" % (dst_ip, dst_port)
                tg.execute(cmd)

        self.step.genStep(cmd)

    def get_min_max_limits(self, sess, src_seg, src_zone, threshold="0"):

        self.step.genInfo("run the configured profile command")
        cli_cmd = 'show ddos profile src-segment %s src-zone %s config' % (src_seg, src_zone)
        profile_config = sess.execute(cli_cmd)
        match_seg_zones = re.search('.*Segment\s+(\w+),\s+Zone\s+(\w+).*', profile_config)
        if match_seg_zones:
            assert_true(match_seg_zones.group(1) == src_seg and match_seg_zones.group(2) == src_zone)

        # threshold_config = re.findall(r'Thresholds:(.*)', profile_config, re.DOTALL)
        th_config = ' '.join(map(str, re.findall(r'Thresholds:(.*)', profile_config, re.DOTALL))).split('\n')
        for elem in th_config:
            if str(threshold) + ' |' in elem:
                threshold_profile = elem.split('|')
                break
        min_max_values = [int(threshold_profile[6].split()[0]), int(threshold_profile[9].split()[0])]
        return min_max_values

    def get_min_max_actions(self, sess, src_seg, src_zone, threshold="0"):

        self.step.genInfo("run the configured profile command")
        cli_cmd = 'show ddos profile src-segment %s src-zone %s config' % (src_seg, src_zone)
        profile_config = sess.execute(cli_cmd)
        match_seg_zones = re.search('.*Segment\s+(\w+),\s+Zone\s+(\w+).*', profile_config)
        if match_seg_zones:
            assert_true(match_seg_zones.group(1) == src_seg and match_seg_zones.group(2) == src_zone)

        # threshold_config = re.findall(r'Thresholds:(.*)', profile_config, re.DOTALL)
        th_config = ' '.join(map(str, re.findall(r'Thresholds:(.*)', profile_config, re.DOTALL))).split('\n')
        for elem in th_config:
            if str(threshold) + ' |' in elem:
                threshold_profile = elem.split('|')
                break
        min_max_values = [threshold_profile[7].strip(), threshold_profile[10].strip()]
        return min_max_values

    def verify_thresholds(self, sess, src_seg, src_zone, min_status, max_status, threshold=0):
        self.step.genInfo("run the threshold-status profile command")
        cli_cmd = 'show ddos profile src-segment %s src-zone %s threshold-status' % (src_seg, src_zone)
        profile_config = sess.execute(cli_cmd)
        profile_config = profile_config.split("\r\n")
        for elem in profile_config:
            if str(threshold) + ' |' in elem:
                threshold_status = elem.split('|')
                break
        min_max_threshold_status = [threshold_status[1].strip(), threshold_status[4].strip()]
        self.step.genInfo('current_min_status: %s, expected_min_status : %s' % (min_max_threshold_status[0], min_status))
        self.step.genInfo('current_max_status: %s, expected_max_status : %s' % (min_max_threshold_status[1], max_status))
        assert_true(min_status == min_max_threshold_status[0])
        assert_true(max_status == min_max_threshold_status[1])

    def verify_threshold_stats_action(self, sess, seg_name, zone_name, src_ip='', th_action=None, tid=0):
        self.step.genStep('Verify Threshold Statistics')
        th_flag = False
        time.sleep(5)
        for i in range(0, 20):
            time.sleep(2)
            th_stats = sess.execute('show ddos profile src-segment %s src-zone %s stats source-ip %s'%(seg_name,zone_name,src_ip))
            match_zone_seg = re.search('Source segment (\w+), zone (\w+) .*, Source IP (.*)', th_stats)
            tid_stats = ' '.join(map(str,re.findall(r'.*Thresholds statistics:(.*)', th_stats, re.DOTALL))).split('\n')
            current_th_action = None
            for th in tid_stats:
                th_id = re.search('\s+(\d+)\s+\|', th)
                if th_id:
                    act_tid = th_id.group(1)
                    if str(act_tid) == str(tid):
                        threshold_stats = th.split('|')
                        current_th_action = threshold_stats[7].strip()
                        self.step.genInfo('current_th_action: %s, expected_th_action : %s' % (current_th_action, th_action))
                        if current_th_action == th_action:
                            th_flag = True
                            break

            if th_flag:
                break

        assert_true(th_flag)

    def verify_threshold_stats_action_for_fps(self, sess, seg_name, zone_name, src_ip='', th_action=None, th_level=1000, tid=0):
        self.step.genStep('Verify Threshold Statistics')
        th_flag = False
        time.sleep(5)
        for i in range(0, 15):
            time.sleep(1)
            th_stats = sess.execute('show ddos profile src-segment %s src-zone %s stats source-ip %s'%(seg_name,zone_name,src_ip))
            # match_zone_seg = re.search('Source segment (\w+), zone (\w+) .*, Source IP (.*)', th_stats)
            tid_stats = ' '.join(map(str,re.findall(r'.*Thresholds statistics:(.*)', th_stats, re.DOTALL))).split('\n')
            # current_th_action = None
            for th in tid_stats:
                th_id = re.search('\s+(\d+)\s+\|', th)
                if th_id:
                    act_tid = th_id.group(1)
                    if str(act_tid) == str(tid):
                        threshold_stats = th.split('|')
                        # current_th_action = threshold_stats[7].strip()
                        # self.step.genInfo('current_th_action: %s, expected_th_action : %s' % (current_th_action, th_action))
                        # if current_th_action == th_action:
                        #     th_flag = True
                        #     break

                        # Unable to send 1000k traffic in a second, so checking if current_th_level is greater than th_level
                        current_th_action = threshold_stats[7].strip()
                        self.step.genInfo('current_th_action: %s, expected_th_action : %s' % (current_th_action, th_action))
                        current_th_level = threshold_stats[6].strip()
                        self.step.genInfo('current_th_level: %s, expected_th_level : %s' % (current_th_level, th_level))
                        if int(current_th_level) > int(th_level):
                            th_flag = True
                            break
            if th_flag:
                break

        assert_true(th_flag)

    def verify_threshold_min_value(self, sess, tga_ses, seg_name, zone_name, src_ip='', min_val=300, tid=0):
        self.step.genStep('Verify min action should be 300')
        th_flag = False
        count = 0
        for i in range(0, 18):
            #time.sleep(1)
            th_stats = sess.execute('show ddos profile src-segment %s src-zone %s stats source-ip %s'%(seg_name,zone_name,src_ip))
            # match_zone_seg = re.search('Source segment (\w+), zone (\w+) .*, Source IP (.*)', th_stats)
            tid_stats = ' '.join(map(str,re.findall(r'.*Thresholds statistics:(.*)', th_stats, re.DOTALL))).split('\n')
            # current_th_action = None
            for th in tid_stats:
                th_id = re.search('\s+(\d+)\s+\|', th)
                if th_id:
                    act_tid = th_id.group(1)
                    if str(act_tid) == str(tid):
                        threshold_stats = th.split('|')
                        current_th_level = threshold_stats[3].strip()
                        self.step.genInfo('current_min_value: %s, expected_min_val : %s' % (current_th_level, min_val))
                        if int(current_th_level) == int(min_val):
                            th_flag = True
                            break
                        else:
                            tga_ses.execute('pkill hping3')
                            time.sleep(20)
            if th_flag:
                break

        assert_true(th_flag)
        if count == 0:
            return True
        return False

    def verify_threshold_stats_zone_action(self, sess, seg_name, zone_name, th_action=None, tid="0"):
        self.step.genStep('Verify Threshold Statistics')
        th_flag = False
        time.sleep(5)
        for i in range(0, 20):
            time.sleep(2)
            th_stats = sess.execute('show ddos profile src-segment %s src-zone %s stats detail'%(seg_name,zone_name))
            match_zone_seg = re.search('Source segment (\w+), zone (\w+) .*, Source IP (.*)', th_stats)
            tid_stats = ' '.join(map(str,re.findall(r'.*Thresholds statistics:(.*)', th_stats, re.DOTALL))).split('\n')
            current_th_action = None
            for th in tid_stats:
                th_id = re.search('\s+(\d+)\s+\|', th)
                if th_id:
                    act_tid = th_id.group(1)
                    if str(act_tid) == str(tid):
                        threshold_stats = th.split('|')
                        current_th_action = threshold_stats[7].strip()
                        self.step.genInfo('current_th_action: %s, expected_th_action : %s' % (current_th_action, th_action))
                        if current_th_action == th_action:
                            th_flag = True
                            break

            if th_flag:
                break

        assert_true(th_flag)

    def verify_smart_burst_stats(self, sess, seg_name, zone_name, label=None, sh_cb_enabled=True):
        self.step.genStep('Verify %s Statistics' % label)
        th_stats = sess.execute('show ddos smart-burst src-segment %s src-zone %s'%(seg_name, zone_name))
        res = th_stats.split('\n')[-1].split("|")
        self.step.genInfo("res: %s" % res)
        if sh_cb_enabled:
            if label == "baseline_plus":
                committed_burst_used = int(res[8].strip())
                excess_burst_used = int(res[11].strip())
                committed_baseline_available = int(res[4])
                self.step.genInfo("committed_burst_used: %s excess_burst_used=%s committed_baseline_available=%s" % (committed_burst_used, excess_burst_used, committed_baseline_available))
                assert_true(committed_burst_used == 0, "committed baseline is using committed burst")
                assert_true(excess_burst_used == 0, "committed baseline is using excess burst")
                assert_true(committed_baseline_available == 0, "committed baseline is available")
            elif label == "committed_burst":
                committed_burst_used = 0
                excess_burst_used = 0
                committed_baseline_available = 0
                for i in range(25):
                    th_stats = sess.execute('show ddos smart-burst src-segment %s src-zone %s' % (seg_name, zone_name))
                    res = th_stats.split('\n')[-1].split("|")
                    self.step.genInfo("res: %s" % res)
                    committed_burst_used = int(res[8].strip())
                    excess_burst_used = int(res[11].strip())
                    committed_baseline_available = int(res[4])
                    self.step.genInfo("committed_burst_used: %s excess_burst_used=%s committed_baseline_available=%s" % (committed_burst_used, excess_burst_used, committed_baseline_available))
                    if committed_baseline_available == 0 and committed_burst_used != 0 and excess_burst_used == 0:
                        break
                    time.sleep(5)
                assert_true(committed_baseline_available == 0, "committed baseline is available")
                assert_true(committed_burst_used != 0, "committed burst is not using committed burst capacity")
                assert_true(excess_burst_used == 0, "committed burst is using excess burst")

            elif label == "excess_burst":
                committed_burst_used = int(res[8].strip())
                excess_burst_used = int(res[11].strip())
                committed_baseline_available = int(res[4])
                self.step.genInfo("committed_burst_used: %s excess_burst_used=%s committed_baseline_available=%s" % (committed_burst_used, excess_burst_used, committed_baseline_available))
                # assert_true(committed_burst_used >= 0, "committed burst is available")
                assert_true(excess_burst_used != 0, "excess burst is not using excess burst")
                assert_true(committed_baseline_available == 0, "committed baseline is available")
            else:
                assert_true(False, "%s label is not matching" % label)
        else:
            committed_burst_sharing = res[9].strip()
            committed_burst_shared = int(res[10].strip())
            excess_burst_used = int(res[11].strip())
            self.step.genInfo("committed_burst_used: %s excess_burst_used=%s" % (committed_burst_shared, excess_burst_used))
            assert_true(committed_burst_sharing == "No", "committed burst sharing is enabled")
            assert_true(committed_burst_shared == 0, "committed burst is shared")
            assert_true(excess_burst_used == 0, "Excess burst is available")

    def verify_committed_baseline_capacity(self, sess, src_seg, src_zone, capacity_value):

        # zone_id = self.get_zone_id_vrf(segment_name=src_seg, zone_name=src_zone)
        self.step.genInfo("run the configured smart-burst command")
        cli_cmd = 'show ddos smart-burst src-segment %s src-zone %s' % (src_seg, src_zone)
        stats_detail = sess.execute(cli_cmd)
        # stats = re.search('%s\s+\|.*' % str(zone_id), stats_detail)
        res = stats_detail.split('\n')[-1].split("|")
        self.step.genInfo("res: %s" % res)
        actual_capacity = res[3].strip()
        self.step.genInfo("expected capacity_value=%s and actual capacity value=%s" % (capacity_value, actual_capacity))
        assert_true(int(capacity_value) == int(actual_capacity), "committed baseline capacity values is not same")

    def verify_denylist(self, sess, src_ip, status):

        dynamic_denylist = None
        for i in range(10):
            dynamic_denylist = sess.execute('show denylist all')
            self.step.genInfo("denylist %s" % dynamic_denylist)
            if src_ip in dynamic_denylist and status in dynamic_denylist:
                break
            else:
                time.sleep(10)
        assert_true(src_ip in dynamic_denylist)
        assert_true(status in dynamic_denylist)

    def change_threshold_profile(self, nepk, proto="", min_label="", max_label="", min_action="", max_action=""):
        protection_profile_json = getGmsRestSession(GmsRestURL.PROTECTION_PROFILE % nepk)
        for tid in protection_profile_json['profiles'][0]['tid']:
            if proto:
                protection_profile_json['profiles'][0]['tid'][tid]['protocol'] = proto
            if min_label:
                protection_profile_json['profiles'][0]['tid'][tid]['min_label'] = min_label
            if max_label:
                protection_profile_json['profiles'][0]['tid'][tid]['miax_label'] = max_label
            if min_action:
                protection_profile_json['profiles'][0]['tid'][tid]['min_action'] = min_action
            if max_action:
                protection_profile_json['profiles'][0]['tid'][tid]['max_action'] = max_action
            postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % nepk, protection_profile_json)

    def delete_protection_profile(self, nepk):
        data={"profiles":[],"profileMaps":[]}
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % nepk, data)

    def verify_alarm(self, sp, source, description, is_present=True):
        self.step.genInfo('Verify Alarm Raised Source: %s Description= %s' % (source, description))
        i = 0
        while i < 20:
            flag = False
            self.step.genInfo('iteration: %s, source= %s, Checking alarm description= %s' % (i, source, description))
            json_data = applianceGetBySp(RestURL.ALARM, sp)
            for alarm in json_data['outstanding']:
                if alarm['source'] == source:
                    if alarm['description'] == description:
                        self.step.genInfo('Alarm Raised Source: %s Description= %s' % (source, description))
                        flag=True
                        break

            if is_present == flag:
                break

            i = i + 1
            self.step.genStep('wait for 30 seconds')
            time.sleep(30)
        self.step.genInfo(json_data)
        if is_present:
            assert_true(flag, "alarm not raised")
        else:
            assert_false(flag, "alarm not cleared")

    def verify_tcp_udp_icmp_ip_drop_counter(self, sess, src_seg, src_zone, src_ip='', stat='Concurrent Flows', count=0):

        if self.proto == 'gre':
            self.proto = 'ip'
        self.step.genInfo("Verify %s counter for %s" % (self.proto, stat))
        stats_detail = sess.execute('show ddos profile src-segment %s src-zone %s stats source-ip %s'%(src_seg, src_zone, src_ip))
        match_seg_zones = re.search('.*segment\s+(\w+),\s+zone\s+(\w+).*', stats_detail)
        if match_seg_zones:
            assert_true(match_seg_zones.group(1) == src_seg and match_seg_zones.group(2) == src_zone)
        stats = re.search('%s\s+\|.*' % self.proto.upper(), stats_detail)
        if stats:
            self.step.genInfo("stats.group(): %s" % (stats.group()))
            if stat == "Concurrent Flows":
                act_count = int(stats.group().split("|")[1].strip())
                self.step.genInfo("act_count %s stat: %s" % (act_count, stat))
                assert_true(act_count > count)
            elif stat == "Embryonic Flows":
                act_count = int(stats.group().split("|")[2].strip())
                self.step.genInfo("act_count %s stat: %s" % (act_count, stat))
                assert_true(act_count > count)
            elif stat == "New Flows":
                act_count = int(stats.group().split("|")[3].strip())
                self.step.genInfo("act_count %s stat: %s" % (act_count, stat))
                assert_true(act_count > count)
            else:
                act_count = int(stats.group().split("|")[4].strip())
                self.step.genInfo("act_count %s stat: %s" % (act_count, stat))
                assert_true(act_count > count)
        else:
            assert_true(False, "%s counter for %s stat not present" % (self.proto, stat))

    def stophpingtraffic(self, sess):
        self.step.genStep('stop traffic')
        for i in range(15):
            res = sess.execute('pkill -9 hping3')
            if res:
                self.step.genStep('traffic is not stopped completely')
                time.sleep(2)
            else:
                self.step.genStep('traffic is stopped completely')
                break
        time.sleep(5)

    # def configure_addos_profile(self, sess, security_settings="asymmetric-routing",src_seg='Default',src_zone='Default', threshold = 1,th_status = "Enabled", classification = 'aggregate', metric = 'concurrent-flows', proto='all', min_threshold = 1, min_action = 'log', max_threshold = 2, max_action = 'drop-excess'):
    #     self.step.genInfo("configure ddos profile")
    #     cli_cmd="ddos profile src-segment %s src-zone %s %s"%(src_seg,src_zone,security_settings)
    #     sess.execute(cli_cmd)
    #     cli_cmd="ddos profile src-segment %s src-zone %s threshold %s %s %s %s %s %s %s %s"%(src_seg,src_zone,threshold,classification,metric,proto,min_threshold,min_action,max_threshold,max_action)
    #     sess.execute(cli_cmd)
    #     enable_profile = "ddos profile src-segment %s src-zone %s enable"%(src_seg,src_zone)
    #     sess.execute(enable_profile)
    #     enable_threshold = "ddos profile src-segment %s src-zone %s threshold %s enable"%(src_seg,src_zone,threshold)
    #     sess.execute(enable_threshold)
    #     self.verify_ddos_profile(sess, security_settings, src_seg,
    #                                src_zone, threshold, th_status, classification,
    #                                metric, proto, min_threshold, min_action,
    #                                max_threshold, max_action)
    #
    # def verify_ddos_profile(self, sess, security_settings="asymmetric-routing", src_seg='Default',
    #                                src_zone='Default', threshold=1, th_status="Enabled", classification='aggregate',
    #                                metric='concurrent-flows', proto='all', min_threshold=1, min_action='log',
    #                                max_threshold=2, max_action='drop-excess'):
    #
    #     self.step.genInfo("Verify the configured profile")
    #     cli_cmd ='show ddos profile src-segment %s src-zone %s config'%(src_seg,src_zone)
    #     profile_config = sess.execute(cli_cmd)
    #     match_seg_zones = re.search('.*Segment\s+(\w+),\s+Zone\s+(\w+).*',profile_config)
    #     if match_seg_zones:
    #         assert_true(match_seg_zones.group(1)==src_seg and match_seg_zones.group(2)==src_zone)
    #     if security_settings == "asymmetric-routing":
    #         match_security_settings = re.search('Asymmetric routing\s+:\s(\w+)',profile_config)
    #         assert_true(match_security_settings.group(1)=="Enabled")
    #     else:
    #         match_security_settings = re.search('Strict 3-way TCP\s+:\s(\w+)', profile_config)
    #         assert_true(match_security_settings.group(1) == "Enabled")
    #
    #     #threshold_config = re.findall(r'Thresholds:(.*)', profile_config, re.DOTALL)
    #     th_config=' '.join(map(str,re.findall(r'Thresholds:(.*)', profile_config, re.DOTALL))).split('\n')
    #     for elem in th_config:
    #         if str(threshold)+ ' |' in elem:
    #             threshold_profile = elem.split('|')
    #             break
    #     #threshold_profile=th_config[3].split('|')
    #     threshold_verify=[threshold,th_status,classification,metric,proto,min_threshold,min_action,max_threshold,max_action]
    #     for i in range (0,len(threshold_profile)):
    #         assert_true(str(threshold_verify[i]) in str(threshold_profile[i].strip()))
    #
    # def verify_ddos_flow(self, sess, src_seg, src_zone,proto,threshold=1,max_action=None,blacklisted=False,drop_counter=False):
    #     stats_detail = sess.execute("show ddos profile src-segment %s src-zone %s stats detail" % (src_seg, src_zone))
    #     match_seg_zones = re.search('.*Segment\s+(\w+),\s+Zone\s+(\w+).*', stats_detail)
    #     if match_seg_zones:
    #         assert_true(match_seg_zones.group(1) == src_seg and match_seg_zones.group(2) == src_zone)
    #     stats = ' '.join(map(str, re.findall(r'Protocol(.*)Current Packet Drop Counters:', stats_detail, re.DOTALL))).split('\n')
    #     stats_verify = [proto,threshold,max_action]
    #     for elem in stats:
    #         if proto.upper() in elem:
    #             proto_stats = elem.split('|')
    #     th_stats= ' '.join(map(str, re.findall(r'Thresholds statistics:(.*)Current Packet Drop Counters:', stats_detail, re.DOTALL))).split('\n')
    #
    #     drop_counters = ' '.join(map(str, re.findall(r'.*Current Packet Drop Counters:(.*)', stats_detail, re.DOTALL))).split('\n')
    #
    #     for th in th_stats:
    #         th_id = re.search('\s+(\d+)\s+\|', th)
    #         if th_id:
    #             tid = th_id.group(1)
    #             threshold_stats = th.split('|')
    #             break
    #     if not blacklisted:
    #         assert_true(int(proto_stats[1])>=1)
    #     else:
    #         assert_true(int(proto_stats[1]) == 0)
    #     if drop_counter:
    #         for counter in drop_counters:
    #             if 'Static Denylist' in counter:
    #                 assert_true(int(counter.split(':')[1]) > 20)
    #
    #     assert_true(self.normalizedText(threshold_stats[5])==self.normalizedText(max_action))
    #
    # def verify_ip_spoof_counter(self,sess,spoof_type,src_seg, src_zone):
    #     self.step.genInfo("Verify IP spoof counter for %s"%spoof_type)
    #     stats_detail = sess.execute("show ddos profile src-segment %s src-zone %s stats detail" % (src_seg, src_zone))
    #     match_seg_zones = re.search('.*Segment\s+(\w+),\s+Zone\s+(\w+).*', stats_detail)
    #     if match_seg_zones:
    #         assert_true(match_seg_zones.group(1) == src_seg and match_seg_zones.group(2) == src_zone)
    #     stats = ' '.join(map(str, re.findall(r'Protocol.*Current Packet Drop Counters:(.*)Current Packet Error Counters:', stats_detail, re.DOTALL))).split('\n')
    #     stats = [x.strip() for x in stats if x != '']
    #     for elem in stats:
    #         match = re.search("IP Spoof .*%s:\s+(\d+)"%spoof_type,elem)
    #         if match:
    #             assert_true(int(match.group(1)) > 10)
    #             self.step.genInfo("Counter increment seen for spoof type %s"%spoof_type)
    #
    #
    # def verify_icmp_udp_drop_counter(self,sess,src_seg, src_zone,err_type='',enabled=True,counter=5):
    #     self.step.genInfo("Verify %s counter for %s"%(self.proto,err_type))
    #     stats_detail = sess.execute("show ddos profile src-segment %s src-zone %s stats detail" % (src_seg, src_zone))
    #     match_seg_zones = re.search('.*Segment\s+(\w+),\s+Zone\s+(\w+).*', stats_detail)
    #     if match_seg_zones:
    #         assert_true(match_seg_zones.group(1) == src_seg and match_seg_zones.group(2) == src_zone)
    #     stats = ' '.join(map(str, re.findall(r'Protocol.*Current Packet Drop Counters:(.*)Current Packet Error Counters:', stats_detail, re.DOTALL))).split('\n')
    #     stats = [x.strip() for x in stats if x != '']
    #     proto=self.proto.upper()
    #     for elem in stats:
    #         match = re.search("%s .*%s:\s+(\d+)"%(proto,err_type),elem)
    #         if match:
    #             if enabled:
    #                 assert_true(int(match.group(1)) >= counter)
    #                 self.step.genInfo("Counter increment seen for %s error type %s"%(self.proto,err_type))
    #             else:
    #                 assert_true(int(match.group(1)) == 0)
    #                 self.step.genInfo("Counter increment is not seen for %s error type %s"%(self.proto,err_type))
    #
    # def getIntfIP(self,sess,intf,cli_type='spcli'):
    #     self.step.genInfo("Get %s interface IP"%intf)
    #     if cli_type=="spcli":
    #         intf_detail= sess.execute('show interface %s brief'%intf)
    #         intf_ip = re.search('[IP | IPv4] address:\s+(\d+.\d+.\d+.\d+)',intf_detail).group(1)
    #     else:
    #         intf_detail = sess.execute('ifconfig %s' % intf)
    #         intf_ip = re.search('inet\s+(\d+.\d+.\d+.\d+)\s+netmask',intf_detail).group(1)
    #     return intf_ip
    #
    # def verifyDHCPStatusOnServer(self, sess, clients):
    #     self.step.genStep("Verify DHCP status on server")
    #     # dhcp_message = sess.execute("service dhcpd status")  # offshore8
    #     dhcp_message = sess.execute("grep -r 'DHCPDISCOVER from' /var/log/messages -1 | tail -2")
    #     self.step.genInfo(dhcp_message)
    #     time.sleep(10)
    #     for client in clients:
    #         assert_true("DHCPDISCOVER from %s" % client[1] in dhcp_message)
    #         # assert_true("DHCPOFFER on %s to %s" % (client[0], client[1]) in dhcp_message)
    #
    # def normalizedText(self,text):
    #     # We are just allowing a-z, A-Z and 0-9 and use lowercase characters
    #     return ''.join(c for c in text if c in asciiAndNumbers).lower()
    #
    # def createBIO_vrf_scale(self, BIOdetail=None,name=None,acl_type=None,fallback=None):
    #     self.step.genStep("Creating overlays")
    #     if fallback==None:
    #         fallback="3"
    #     acl = "Overlay_" + name
    #     if acl_type==None:
    #         overlay_acl="overlayAcl"
    #         value_acl = """{\"data\":{\"""" + acl + """\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"""
    #     else:
    #         overlay_acl="acl"
    #         value_acl =acl_type
    #     if BIOdetail is None:
    #         BIOdetail = {"name":name,"topology":{"topologyType":1,"hubs":[],"useRegions":False,"externalHubs":[]},"match":{overlay_acl:value_acl},"brownoutThresholds":{"loss":0,"latency":0,"jitter":0},"wanPorts":{"primary":["1","6","2","7"],"backup":["3"],"multiCrossConnect":{}},"bondingPolicy":2,"useBackupOnBrownout":False,"trafficClass":"1","tunnelUsagePolicy":{},"boostTraffic":False,"overlayFallbackOption":fallback,"lanDscp":"trust-lan","wanDscp":"be","internetPolicy":{"policyList":["backhaul_via_overlay"],"localBreakout":{"primary":["6","2"],"backup":["3"]}},"zoneId":0}
    #
    #     self.gmsrest = GmsRest()
    #     self.gmsrest.removeApplyOverlay()
    #     #logger.info(BIOdetail)
    #     postGmsRestSession(tail_url="gms/overlays/config", post_data=BIOdetail)
    #
    # def configPortOnServer(self,protocol,port,sess=None,tcp_ssl=False):
    #     self.clear_buffer(sess)
    #     self.step.genInfo("Configure rsyslog server with protocol %s port %s"%(protocol,port))
    #     if tcp_ssl:
    #         out1= sess.execute('rm -f /etc/rsyslog.conf')
    #         out = sess.execute('yes | cp -rf /etc/rsyslog.conf.tcpssl /etc/rsyslog.conf')
    #     else:
    #         out1= sess.execute('rm -f /etc/rsyslog.conf')
    #         out = sess.execute('yes | cp -rf /etc/rsyslog.conf.tcpudp /etc/rsyslog.conf')
    #     time.sleep(5)
    #     cli_cmd = f'''sed -i -e 's/type="im{protocol}" port=".*"/type="im{protocol}" port="{port}"/g' /etc/rsyslog.conf\n'''
    #     out=sess.execute(cli_cmd)
    #     self.clear_buffer(sess)
    #     out=sess.execute('service rsyslog restart')
    #
    # def clear_buffer(self,*child):
    #     for s in child:
    #         try:
    #             s.sendline(' ')
    #             s.sendline('')
    #             time.sleep(4)
    #             s.read_nonblocking(1000000,2)
    #         except pexpect.TIMEOUT:
    #             pass
    #         finally:
    #             s.prompt(1)
    #
    # def verifylogging(self,session=None,sp=None,log_enable=True):
    #     #self.clear_buffer(session)
    #     #self.clearLogs()
    #     time.sleep(20)
    #     if sp == None:
    #         sp = self.sps[0]
    #     # to ignore case add -i in grep cmd
    #     #ecv_logs = self.tgs[0]['tgsess'].execute('tail -n 20 /var/log/messages | grep %s' % sp['name'])
    #     tg_cli_execute = ["pkill tail","> /etc/out.txt","tail -f -n 1 /var/log/messages | grep -i %s >> /etc/out.txt&"%sp['name'],"cat /etc/out.txt"]
    #     for i in range(0,5):
    #         for cli_cmd in tg_cli_execute:
    #             #self.clear_buffer(session)
    #             time.sleep(5)
    #             out = session.execute(cli_cmd)
    #         if sp['name'].lower() in out or sp['name'].upper() in out:
    #                 break
    #
    #
    #     ecv_logs=out
    #     logger.info(ecv_logs)
    #
    #     if log_enable:
    #         self.step.genInfo("Verify log file that it has logs from %s"% sp['name'])
    #         assert_true(ecv_logs)
    #         self.step.genInfo("Logs from %s is present in remote server log"%sp['name'])
    #     else:
    #         self.step.genInfo("Verify log file that it has no logs from %s" % sp['name'])
    #         assert_false(ecv_logs)
    #         self.step.genInfo("Logs from %s is not present in remote server log as expected" % sp['name'])
    #
    #
    # def configureSubInterfaceFromAppliance(self, json_data, sp='', interface_name="lan0", vlan_id=10, vlan_int_ip=None,
    #                                        appliance_name="spc"):
    #     if sp == '':
    #         sp = self.sps[0]
    #     for mIf in json_data['modeIfs']:
    #         if mIf['ifName'] == interface_name:
    #             vlan_ip = vlan_int_ip
    #             vlan_id = vlan_id
    #             vlan_next = ""
    #             subInterface_data = {
    #                 "ip": vlan_ip,
    #                 "mask": "24",
    #                 "vlan": vlan_id,
    #                 "subif": None,
    #                 "wanNexthop": "",
    #                 "wanSide": False if interface_name.startswith("lan") else True,
    #                 "lanSide": False if interface_name.startswith("wan") else True,
    #                 "dhcp": False,
    #                 "harden": 0,
    #                 "behindNAT": "none",
    #                 "label": "",
    #                 "maxBW": {"outbound": "4000"}
    #             }
    #             mIf["applianceIPs"].append(subInterface_data)
    #     self.step.genInfo(json.dumps(json_data))
    #     ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, sp)
    #     return ret
    #
    #
    #
    # def get_min_max_action_list(self,proto,tid,src_based = False):
    #     min_action_list = []
    #     max_action_list = []
    #     for id in tid:
    #         if tid[id]['protocol'] == proto or tid[id]['protocol'] == 'all':
    #             min_action_list.append(tid[id]['min_action'])
    #             max_action_list.append(tid[id]['max_action'])
    #         else:
    #             if not src_based:
    #                 min_action_list.append('none')
    #                 max_action_list.append('none')
    #     all_th_action = [min_action_list, max_action_list]
    #     return all_th_action
    #
    # # def verify_firewall_log(self,sess,src_ip,block_source=False,proto=""):
    # #     if proto=="":
    # #         proto = self.proto
    # #     nepk= self.nepk_list[0]
    # #     if self.tid_list == []:
    # #         protection_profile_json = getGmsRestSession(GmsRestURL.PROTECTION_PROFILE % nepk)
    # #         for tid in protection_profile_json['profiles'][0]['tid']:
    # #             if protection_profile_json['profiles'][0]['tid'][tid]['protocol'] == self.proto or protection_profile_json['profiles'][0]['tid'][tid]['protocol'] == "all":
    # #                 self.tid_list.append(tid)
    # #     applianceCliToShell(sess)
    # #     cli_execute = ["pkill tail", "> /etc/out.txt",
    # #                       "tail -f -n 10 /var/log/firewall | grep %s >> /etc/out.txt &" %'LogType:Firewall']
    # #     for cmd in cli_execute:
    # #         sess.execute(cmd)
    # #         time.sleep(5)
    # #     time.sleep(10)
    # #     sess.execute('pkill tail')
    # #     self.step.genInfo("Verify the logs are present in firewall /var/log/firewall file")
    # #     firewall_log = sess.execute('cat /etc/out.txt')
    # #     assert_true(firewall_log)
    # #     applianceShellToCli(sess)
    # #     if src_ip == '':
    # #         src_ip = "Any"
    # #     assert_true(" Event:DoS threshold Min Action raised, SrcAddr:%s"%src_ip in firewall_log or " Event:DoS threshold Max Action raised, SrcAddr:%s" %src_ip in firewall_log)
    # #     if block_source:
    # #         assert_true("ThresholdAction:blacklist-source" in firewall_log)
    # #         self.verify_denylist(sess=sess,ip=src_ip)
    # #     for tid in self.tid_list:
    # #         try:
    # #             assert_true("ThresholdId:%s"%tid in firewall_log)
    # #         except Exception as E:
    # #             self.step.genInfo("Log for thid %s is not seen"%tid)
    # #     self.verify_alarm(self.sps[0])



    # def add_address_group(self,ag_name,includedIP,excludedIP):
    #     self.step.genInfo("Adding address group %s"%ag_name)
    #     json_data = {
    #         "name": ag_name,
    #         "type": "AG",
    #         "rules": [
    #             {
    #                 "includedIPs": includedIP,
    #                 "excludedIPs": excludedIP,
    #                 "includedGroups": [],
    #                 "comment": ""
    #             }
    #         ]
    #     }
    #     ag_group=getGmsRestSession(GmsRestURL.ADDRESS_GROUP)
    #     ret = postGmsRestSession(GmsRestURL.ADDRESS_GROUP, json_data)
    #
    # def del_address_group(self,ag_name):
    #     self.step.genInfo("Deleting address group %s"%ag_name)
    #     deleteGmsRestSession(GmsRestURL.ADDRESS_GROUP_DELETE % ag_name)
    #
    # # def verify_denylist(self,sess,ip):
    # #     self.step.genInfo('Verify the blacklisted ip is captured in dynamic deny list')
    # #     sess.execute('enable')
    # #     dynamic_denylist = sess.execute('show denylist all')
    # #     assert_true(ip in dynamic_denylist)
    # #     assert_true("In force" in dynamic_denylist)
    # #     time.sleep(5)
    # #     sess.execute('clear denylist all')
    #
    # def clear_config(self,tg,sess):
    #     self.step.genInfo("Kill all traffic and restart ddos")
    #     tg.execute('pkill hping3')
    #     sess.execute("clear ddos stats")
    #     sess.execute("no ddos enable")
    #     time.sleep(10)
    #     sess.execute("ddos enable")
    #     sess.execute('clear denylist all')
    #     time.sleep(60)
    #
    # def clearLogs(self,tg=''):
    #     self.step.genInfo("Clear log file")
    #     if tg == '':
    #         tg = self.tg_ses[0]
    #     #self.clear_buffer(self.tgs[0]['tgsess'])
    #     tg.execute("> /var/log/messages")
    #
    #
    # def cleanup_overlays(self):
    #     self.step.genStep('Get Interface labels from GMS and push labels to appliances')
    #     self.gmsrest.removeApplyOverlay()
    #     self.gmsrest.delOverlays()
    #     self.gmsrest.renameInterfaceLabels()
    #     self.wan_labels = self.gmsrest.getWANLabels()
    #     self.lan_labels = self.gmsrest.getLANLabels()
    #     self.gmsrest.pushLabels()
    #
    # def Update_vrf_deployment(self,session,interface,vrf,vrf_zone_id=None):
    #
    #     json_data = applianceGetBySp(RestURL.DEPLOYMENT, session)
    #     if vrf_zone_id==None:
    #         vrf_zone = getGmsRestSession(GmsRestURL.VRF_ZONES_MAP)
    #         zone_id=vrf_zone[str(vrf)]["0"]["id"]
    #     else:
    #         zone_id=vrf_zone_id
    #     for i in json_data["modeIfs"]:
    #         if i["ifName"]==interface:
    #             logger.info(i["applianceIPs"][0]["vrf"])
    #             for j in i["applianceIPs"]:
    #                 j["vrf"]=vrf
    #                 j["zone"] = zone_id
    #     self.step.genInfo(json_data)
    #     appliancePostBySp(RestURL.DEPLOYMENT, json_data, session)
    #
    #
    # def configACL(self, state='enable'):
    #     self.step.genStep("Config(%s) ACL: %s" % (state, self.acl_name))
    #     for sp, sess in enumerate(self.spsessions):
    #         for acl in self.acl_config:
    #             if state=='disable':
    #                 self.step.genStep("Remove Access-List %s from appliance %s" % (acl[0], self.sp_names[sp]))
    #                 sess.execute('no access-list %s %s' % (self.acl_name, acl[0]))
    #             else:
    #                 self.step.genStep("Add Access-List %s on appliance %s" % (acl[0], self.sp_names[sp]))
    #                 sess.execute('access-list %s %s %s matchstr %s' % (self.acl_name, acl[0], acl[2], acl[1]))
    #                 sess.execute('access-list %s %s comment ""' % (self.acl_name, acl[0]))
    #         time.sleep(5)
    #
    # def configInterfaceLabel(self):
    #     self.step.genStep("Interface Lables, lan: [%s], wan: [%s]" % (self.lan_labels, self.wan_labels))
    #     self.step.genStep("Use label MPLS for SP1 wan0 SP2 wan0 and SP3 wan0")
    #     self.step.genStep("Use label Internet for SP1 wan1 SP2 wan1 and SP4 wan0")
    #     lan0_label = int(self.lan_labels['Data'])
    #     lan1_label = int(self.lan_labels['Voice'])
    #     wan0_label = int(self.wan_labels['MPLS'])
    #     wan1_label = int(self.wan_labels['Internet'])
    #     self.step.genStep('Config interface labels on %s' % self.sp_names[0])
    #     self.spsessions[0].execute('system router rtr1 ip %s label %s' % (self.sp0_lan0_ip, lan0_label))
    #     self.spsessions[0].execute('system router rtr2 ip %s label %s' % (self.sp0_lan1_ip, lan1_label))
    #     self.spsessions[0].execute('system router rtr3 ip %s label %s' % (self.sp0_wan0_ip, wan0_label))
    #     self.spsessions[0].execute('system router rtr4 ip %s label %s' % (self.sp0_wan1_ip, wan1_label))
    #
    #     self.step.genStep('Config interface labels on %s' % self.sp_names[1])
    #     self.spsessions[1].execute('system router rtr1 ip %s label %s' % (self.sp1_lan0_ip, lan0_label))
    #     self.spsessions[1].execute('system router rtr2 ip %s label %s' % (self.sp1_lan1_ip, lan1_label))
    #     self.spsessions[1].execute('system router rtr3 ip %s label %s' % (self.sp1_wan0_ip, wan0_label))
    #     self.spsessions[1].execute('system router rtr4 ip %s label %s' % (self.sp1_wan1_ip, wan1_label))
    #
    #     self.step.genStep('Config interface labels on %s' % self.sp_names[2])
    #     self.spsessions[2].execute('system router rtr1 ip %s label %s' % (self.sp2_lan0_ip, lan0_label))
    #     self.spsessions[2].execute('system router rtr2 ip %s label %s' % (self.sp2_wan0_ip, wan1_label))
    #
    #
    # def configOverlayManagerProperties(self, state='enable'):
    #     self.step.genStep("Config Overlay Manager Settings to %s auto flow re-classify" % state.capitalize())
    #     com_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
    #     self.step.genInfo("Get com_data: \r\n%s" % com_data)
    #     com_data['enable'] = True if state=='enable' else False
    #     ret = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, com_data)
    #     self.step.genInfo(ret)
    #
    # def createOverlay(self):
    #     self.step.genStep("Delete all exist tunnels")
    #     deleteTunnel(self.spsessions)
    #     self.step.genStep("Sleep 15 seconds")
    #     time.sleep(15)
    #     self.step.genStep("Setup Overlay")
    #     ol = self.ol_name
    #     self.step.genStep("Add a new overlay '%s' in GMS Business Intent Overlays page." % ol)
    #     data = {
    #         "name": ol,
    #         'topology': {'topologyType': 1, 'hubs': []},
    #         "match": {"acl": self.acl_name},
    #         "useBackupOnBrownout": False,
    #         'crossConnect': self.overlay_cross_connect,
    #         'bondingPolicy': self.overlay_bonding_policy,
    #         'trafficClass': self.overlay_traffic_class,
    #         'boostTraffic': self.overlay_boost_traffic,
    #         "wanPorts": {"primary": [self.wan_labels['MPLS'],self.wan_labels['Internet']], "backup": []}
    #     }
    #     self.ol_id = self.gmsrest.addOverlay(data)
    #     self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
    #     self.step.genStep('Sleep 60 seconds')
    #     time.sleep(60)
    #     for sp, sess in enumerate(self.spsessions):
    #         self.step.genStep("Verify overlay(count:2)/underlay(count:2) tunnels are applied by overlay on %s" % sess.hostname)
    #         self.verifyTunnelsUpCount(sess, max_tun=4, loops=40, interval=20)
    #
    # def verifyTunnelsUpCount(self, spsession, max_tun, loops=10, interval=10, passthroughinclude=False):
    #     # Verify tunnels are created and up - active
    #     # The number of "Up - Active" should be equal to the number of tunnels
    #     logging.info("Verify expected number of tunnels are created and up/active on %s." % spsession.hostname)
    #     enough_tunnels = False
    #     for j in range(loops):
    #         logging.info("loops: %s, executing show tunnel summary on %s" % (j, spsession.hostname))
    #         response = spsession.execute("show tunnel summary")
    #         count1 = response.count("Up - ")
    #         count2 = len(re.findall("passThrough_.*Up - ", response))
    #         if passthroughinclude:
    #             count = count1
    #             logging.info("%s tunnels are created and up/active on %s." % (count, spsession.hostname))
    #         else:
    #             count = count1 - count2
    #             if count > 0:
    #                 logging.info("%s tunnels are created and up/active except passThrough tunnels on %s." % (
    #                 count, spsession.hostname))
    #             else:
    #                 logging.info("0 tunnels are created and up/active %s." % spsession.hostname)
    #         if count >= max_tun:
    #             enough_tunnels = True
    #             break
    #         time.sleep(interval)
    #     assert_true(enough_tunnels, "Expected number of up tunnels are not setup on %s." % spsession.hostname)
    #
    # def create_route_policies(self, spa):
    #     '''
    #     Adds a rule to map1,
    #     select application ICMP, TCP,UDP
    #     traffic via underlay tunnel
    #     :return:
    #     '''
    #     self.step.genStep("post data to add new map1 to routepolicy")
    #     underlay_tunnels = applianceGetBySp(RestURL.TUNNELS, spa)
    #     for tunnel_id, tunnel in list(underlay_tunnels.items()):
    #         if tunnel['gms_marked'] and tunnel['admin'] == 'up' and self.all_wan_labels[0] in tunnel["alias"]:
    #             underlay_tunnel, underlay_tunnel_name = tunnel_id, tunnel["alias"]
    #             break
    #     data_to_post = {"options": {"activeMap": "map1"},
    #                 "data": {"map1": {"self": "map1","prio": {"10": {"self": 10, "comment": "", "gms_marked": False,
    #                  "match": {"0": {"self": 0, "acl": "", "protocol": "icmp"}},
    #                 "set": {"0": {"self": 0,"auto_ena": False,"auto_mod": "default","auto_overlay": 0,"auto_prefif": "none","down_action": "pass-through","drop_ena": False ,
    #                 "passthru_ena": False,"passthru_shape_ena": True,"peer": "","tun_pri": underlay_tunnel}}},
    #                 "20": { "self": 20,"comment": "","gms_marked": False,
    #                 "match": {"0": { "self": 0,"acl": "", "protocol": "tcp"}},
    #                 "set": { "0": { "self": 0,"auto_ena": False,"auto_mod": "default","auto_overlay": 0,"auto_prefif": "none","down_action": "pass-through","drop_ena": False ,
    #                 "passthru_ena": False,"passthru_shape_ena": True,"peer": "","tun_pri": underlay_tunnel}}},
    #                 "30": {"self": 30, "comment": "", "gms_marked": False,
    #                 "match": { "0": {"self": 0, "acl": "", "protocol": "udp"}},
    #                 "set": {"0": {"self": 0,"auto_ena": False,"auto_mod": "default","auto_overlay": 0,"auto_prefif": "none","down_action": "pass-through","drop_ena": False ,
    #                 "passthru_ena": False,"passthru_shape_ena": True,"peer": "","tun_pri": underlay_tunnel}}},
    #                 "65535": {"self": 65535,"comment": "","gms_marked": False,"match": { "0": {"self": 0, "acl": ""}},"set": {"0": {"self": 0,"auto_ena": True,"auto_mod": "default","auto_overlay": 0,"auto_prefif": "none","down_action": "pass-through","drop_ena": False,
    #                 "passthru_ena": False,"passthru_shape_ena": True,"peer": "","tun_pri": ""}}}}}}}
    #     appliancePostBySp(RestURL.ROUTE_MAPS, data_to_post, spa)
    #     return underlay_tunnel_name
    #
    # def del_route_policies(self,spa):
    #     '''
    #     To delete added 10,20,30 priority rules in 'map1'.
    #     :param spa:
    #     :return:
    #     '''
    #     self.step.genStep("Delete route policies.")
    #     data_to_post = {
    #         "map1":{
    #             "10":"",
    #             "20":"",
    #             "30":""
    #     }
    #     }
    #     appliancePostBySp(RestURL.ROUTE_MAP_DELETE, data_to_post, spa)
    #
    # def create_auto_opt_route_policies(self, spa):
    #     '''
    #     Adds a rule to map1,
    #     select protocol ICMP, TCP,UDP
    #     :return:
    #     '''
    #     self.step.genStep("post data to add new map1 to optimization policy")
    #     data_to_post ={"options":{"activeMap":"map1"},"data":{"map1":{"prio":
    #                    {"10":{"comment":"","set":{"0":{"payload_ena":True,"proxy_type":"tcp-only","netmem_mode":1,"header_ena":True,"adv_options":{"wan_congestion_control":2,"wan_window_scale_factor":8,"slow_lan_threshold":9,"w2l_buf_max":64000000,"l2w_buf_max":64000000,"tcp_coalesce":1,"tcp_mss_cap":1,"tcp_lan_opt":1,"tcp_rpol_override":1,"tcp_auto_reset":0,"tcp_ibl":0,"tcp_e2efin":1,"tcp_slowlan_winpenalty":1,"tcp_lanside_wsfclamp":0,"tcp_persistdrop":120,"tcp_keepintvl":30,"tcp_keepcnt":8,"tcp_keepidle":600}}},"match":{"0":{"acl":"","protocol":"icmp"}}},
    #                    "20":{"comment":"","set":{"0":{"payload_ena":True,"proxy_type":"tcp-only","netmem_mode":1,"header_ena":True,"adv_options":{"wan_congestion_control":2,"wan_window_scale_factor":8,"slow_lan_threshold":9,"w2l_buf_max":64000000,"l2w_buf_max":64000000,"tcp_coalesce":1,"tcp_mss_cap":1,"tcp_lan_opt":1,"tcp_rpol_override":1,"tcp_auto_reset":0,"tcp_ibl":0,"tcp_e2efin":1,"tcp_slowlan_winpenalty":1,"tcp_lanside_wsfclamp":0,"tcp_persistdrop":120,"tcp_keepintvl":30,"tcp_keepcnt":8,"tcp_keepidle":600}}},"match":{"0":{"acl":"","protocol":"tcp"}}},
    #                    "30":{"comment":"","set":{"0":{"payload_ena":True,"proxy_type":"tcp-only","netmem_mode":1,"header_ena":True,"adv_options":{"wan_congestion_control":2,"wan_window_scale_factor":8,"slow_lan_threshold":9,"w2l_buf_max":64000000,"l2w_buf_max":64000000,"tcp_coalesce":1,"tcp_mss_cap":1,"tcp_lan_opt":1,"tcp_rpol_override":1,"tcp_auto_reset":0,"tcp_ibl":0,"tcp_e2efin":1,"tcp_slowlan_winpenalty":1,"tcp_lanside_wsfclamp":0,"tcp_persistdrop":120,"tcp_keepintvl":30,"tcp_keepcnt":8,"tcp_keepidle":600}}},"match":{"0":{"acl":"","protocol":"udp"}}},
    #                    "10020":{"comment":"","set":{"0":{"payload_ena":True,"proxy_type":"ssl","netmem_mode":1,"header_ena":True,"adv_options":{"wan_congestion_control":2,"wan_window_scale_factor":8,"slow_lan_threshold":9,"w2l_buf_max":4000000,"l2w_buf_max":4000000,"tcp_coalesce":1,"tcp_lan_opt":1,"tcp_rpol_override":1,"tcp_auto_reset":0,"tcp_mss_cap":1,"tcp_ibl":0,"tcp_e2efin":1,"tcp_slowlan_winpenalty": 1,"tcp_persistdrop":120,"tcp_lanside_wsfclamp":0,"tcp_keepidle":600,"tcp_keepcnt":8,"tcp_keepintvl":30}}},"match":{"0":{"acl":"","protocol":"tcp","either_port": "443"}}},
    #                    "10070": {"comment": "", "set":{ "0": {"payload_ena": True, "proxy_type": "tcp-only","netmem_mode": 1,"header_ena": True,"adv_options": {"wan_congestion_control": 2, "wan_window_scale_factor": 8,"slow_lan_threshold": 9, "w2l_buf_max": 4000000,"l2w_buf_max": 4000000, "tcp_coalesce": 1, "tcp_lan_opt": 1,"tcp_rpol_override": 1, "tcp_auto_reset": 0, "tcp_mss_cap": 1,"tcp_ibl": 0, "tcp_e2efin": 1, "tcp_slowlan_winpenalty": 1,"tcp_persistdrop": 120, "tcp_lanside_wsfclamp": 0,"tcp_keepidle": 600, "tcp_keepcnt": 8, "tcp_keepintvl": 30}}},"match": {"0": {"acl": "", "protocol": "tcp", "either_port": "9100"}}},
    #                     "65535":{"comment":"","set":{"0":{"payload_ena":True,"proxy_type":"tcp-only","netmem_mode":1,"header_ena":True,"adv_options":{"wan_congestion_control":2,"wan_window_scale_factor":8,"slow_lan_threshold":9,"w2l_buf_max":4000000,"l2w_buf_max":4000000,"tcp_coalesce":1,"tcp_mss_cap":1,"tcp_lan_opt":1,"tcp_rpol_override":1,"tcp_auto_reset":0,"tcp_ibl":0,"tcp_e2efin":1,"tcp_slowlan_winpenalty":1,"tcp_lanside_wsfclamp":0,"tcp_persistdrop":120,"tcp_keepintvl":30,"tcp_keepcnt":8,"tcp_keepidle":600}}},"match":{"0":{"acl":""}}}
    #                    }}}}
    #     appliancePostBySp(RestURL.OPTIMIZATION_MAPS, data_to_post, spa)
    #
    # def del_auto_opt_route_policies(self, spa):
    #     '''
    #     To delete added 10,20,30 priority rules in 'map1'.
    #     :param spa:
    #     :return:
    #     '''
    #     self.step.genStep("Delete optimization policies.")
    #     data_to_post = {
    #         "map1":{
    #             "10":"",
    #             "20":"",
    #             "30":""
    #     }
    #     }
    #     appliancePostBySp(RestURL.OPTIMIZATION_MAP_DELETE, data_to_post, spa)
    #
    # def get_network_address(self,ip_address, subnet_mask):
    #     # Convert IP address and subnet mask to binary
    #     ip_binary = ''.join(format(int(octet), '08b') for octet in ip_address.split('.'))
    #     subnet_binary = ''.join(format(int(octet), '08b') for octet in subnet_mask.split('.'))
    #
    #     # Perform bitwise AND operation
    #     network_binary = ''.join(
    #         str(int(ip_bit) and int(subnet_bit)) for ip_bit, subnet_bit in zip(ip_binary, subnet_binary))
    #
    #     # Convert the result back to decimal form
    #     network_address = '.'.join(str(int(network_binary[i:i + 8], 2)) for i in range(0, 32, 8))
    #
    #     return network_address
    #
    #
    #
    # def add_protection_profile(self,name=None,zoneid=None,sp=None):
    #     data={
    #     'profiles': [{
    #         'self': 0,
    #         'aggr_age_time': 20,
    #         'blacklist': '',
    #         'blacklist_time': 900,
    #         'comment': '',
    #         'discard_non_syn_tcp': True,
    #         'dpi_app_verify': True,
    #         'embryonic_time': 30,
    #         'enable': True,
    #         'ftp_bounce_attack': True,
    #         'ftp_fake_client_attack': True,
    #         'icmp_verify': True,
    #         'is_asymmetric': False,
    #         'preset_threshold_type': 'strict',
    #         'profile_name': name,
    #         'rst_verify': True,
    #         'spoof_check': True,
    #         'strict_3way_tcp': True,
    #         'tid': {
    #             '0': {
    #                 'self': 0,
    #                 'classification': 'source-ip',
    #                 'enable': True,
    #                 'is_custom_type': False,
    #                 'max_action': 'drop-excess',
    #                 'max_value': 0,
    #                 'max_value_percent': 2,
    #                 'metric': 'concurrent-flows',
    #                 'min_action': 'log',
    #                 'min_value': 0,
    #                 'min_value_percent': 1,
    #                 'protocol': 'all'
    #             },
    #             '1': {
    #                 'self': 1,
    #                 'classification': 'source-ip',
    #                 'enable': True,
    #                 'is_custom_type': False,
    #                 'max_action': 'drop-excess',
    #                 'max_value': 0,
    #                 'max_value_percent': 0.6000000238418579,
    #                 'metric': 'new-flows',
    #                 'min_action': 'aggressive-ageing',
    #                 'min_value': 0,
    #                 'min_value_percent': 0.4000000059604645,
    #                 'protocol': 'all'
    #             },
    #             '2': {
    #                 'self': 2,
    #                 'classification': 'source-ip',
    #                 'enable': True,
    #                 'is_custom_type': False,
    #                 'max_action': 'drop-excess',
    #                 'max_value': 0,
    #                 'max_value_percent': 0.8999999761581421,
    #                 'metric': 'embryonic-flows',
    #                 'min_action': 'aggressive-ageing',
    #                 'min_value': 0,
    #                 'min_value_percent': 0.6000000238418579,
    #                 'protocol': 'all'
    #             },
    #             '3': {
    #                 'self': 3,
    #                 'classification': 'aggregate',
    #                 'enable': True,
    #                 'is_custom_type': False,
    #                 'max_action': 'drop-excess',
    #                 'max_value': 0,
    #                 'max_value_percent': 30,
    #                 'metric': 'concurrent-flows',
    #                 'min_action': 'aggressive-ageing',
    #                 'min_value': 0,
    #                 'min_value_percent': 15,
    #                 'protocol': 'all'
    #             }
    #         },
    #         'udp_verify': True,
    #         'whitelist': ''
    #     }],
    #     'profileMaps': [{
    #         'zone_id': int(zoneid),
    #         'profile_name': name
    #     }]
    # }
    #     postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % sp, data)
    #
    #
    #

    # def check_defaultIntersegment_SNAT(self):
    #     """
    #     Rest API returns empty dict if all segment's SNAT rule is enabled
    #     if any of snat rule is disabled then rest api returns non empty dict.
    #     :return:
    #     """
    #     self.step.genStep("Checking whether SNAT rule enabled for all segments")
    #     snat_data = getGmsRestSession(GmsRestURL.VRF_SNAT)
    #     assert_true(snat_data=={},"Few snat rules are disabled: %s"%snat_data)
    #
    # # def GetFlowWithVrfId1(self, netpk=None, src=None, dst=None, protocol=None, port=None, vrf1=None, vrf2=None,
    #                       dscp="any", zone1=None, zone2=None, port1=None, port2=None, uptime=None):
    #     # get specific flow details with sequence id and flow id
    #     self.step.genStep("Fetching Flow with src and dst ip")
    #     if uptime == None:
    #         uptime = "last5m"
    #     if vrf1 and port:
    #         self.url = "flow?" + "nePk="+ netpk + "&ip1=" + src + "&ip2=" + dst + "&port2=" + port + "&ipEitherFlag=true&portEitherFlag=true&vrf1=" + str(
    #             vrf1) + "&vrf2=" + str(
    #             vrf2) + "&protocol=" + protocol + "&dscp=any&filter=all&edgeHA=false&builtIn=false&uptime=" + uptime + "&bytes=total&duration=any&"
    #     elif vrf1 and zone1:
    #         self.url = self.url = "flow?" + "nePk="+ netpk + "&ip1=" + src + "&ip2=" + dst + "&ipEitherFlag=true&portEitherFlag=true&vrf1=" + str(
    #             vrf1) + "&vrf2=" + str(vrf2) + "&protocol=" + protocol + "&dscp=any&zone1=" + str(
    #             zone1) + "&zone2=" + str(
    #             zone2) + "&filter=all&edgeHA=false&builtIn=false&uptime=" + uptime + "&bytes=total&duration=any&"
    #     elif vrf1:
    #         self.url = "flow?" + "nePk="+ netpk + "&ip1=" + src + "&ip2=" + dst + "&ipEitherFlag=true&portEitherFlag=true&vrf1=" + str(
    #             vrf1) + "&vrf2=" + str(
    #             vrf2) + "&protocol=" + protocol + "&dscp=any&filter=all&edgeHA=false&builtIn=false&uptime=" + uptime + "&bytes=total&duration=any&"
    #     elif port1 and port2:
    #         self.url = "flow?" + "nePk="+ netpk + "&ip1=" + src + "&port1=" + port1 + "&ip2=" + dst + "&port2=" + port2 + "&ipEitherFlag=true&portEitherFlag=true&protocol=" + protocol + "&dscp=any&filter=all&edgeHA=false&builtIn=false&uptime=" + uptime + "&bytes=total&duration=any&"
    #     elif protocol=="icmp":
    #         self.url = "flow?" + "nePk="+ netpk + "&ip1=" + src + "&ip2=" + dst + "&ipEitherFlag=true&portEitherFlag=true&protocol=" + protocol + "&dscp=any&filter=all&edgeHA=false&builtIn=false&uptime=" + uptime + "&bytes=total&duration=any&"
    #     elif port:
    #         self.url = "flow?" + "nePk="+ netpk + "&ip1=" + src + "&ip2=" + dst + "&port2=" + port + "&ipEitherFlag=true&portEitherFlag=true&protocol=" + protocol + "&dscp=any&filter=all&edgeHA=false&builtIn=false&uptime=" + uptime + "&bytes=total&duration=any&"
    #
    #     self.step.genStep(self.url)
    #     self.af1 = getGmsRestSession(self.url)
    #     ##self.step.genInfo(self.af1)
    #     fl_lst = [x for x in self.af1["flows"] if src and dst in x]
    #     ##self.step.genInfo(fl_lst)
    #     if len(fl_lst) >= 1:
    #         for i in fl_lst:
    #             if dst in i:
    #                 id = i[0]
    #                 seq = i[1]
    #                 break
    #             else:
    #                 return False
    #         self.getflowurl = "flow/flowDetails2?nePk=" + netpk + "&id=" + str(id) + "&seq=" + str(seq)
    #         self.af2 = getGmsRestSession(self.getflowurl)
    #         ##self.step.genInfo(self.af2)
    #         return self.af2
    #     else:
    #         ##self.step.genInfo("Flow not found")
    #         return False
    #
    # def getFlowDetailRest(self, src_ip, dst_ip, port, sp):
    #     """
    #     Get flow details from rest api by specifying src/dst ip and port.
    #     :param src_ip:
    #     :param dst_ip:
    #     :param port:
    #     :param sp:
    #     :return:
    #     """
    #     self.step.genStep("Get flow details(src: %s, dst: %s, port: %s)." % (src_ip, dst_ip, port))
    #     import ipaddress
    #
    #     flows = applianceGetBySp(RestURL.FLOWS_LAST5, sp)['flows']
    #     self.step.genInfo(flows)
    #     src_ip = ipaddress.ip_address(src_ip)
    #     dst_ip = ipaddress.ip_address(dst_ip)
    #
    #     flow = \
    #         [x for x in flows if port in [str(x[10]), str(x[17])] and src_ip == ipaddress.ip_address(x[9]) and  (dst_ip == ipaddress.ip_address(x[16]))][0]
    #     details = {}
    #     raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), sp)
    #     self.step.genInfo(raw_info)
    #     for info in raw_info:
    #         for tab in list(info.keys()):
    #             tab = str(tab).strip()
    #             details[tab] = {}
    #             for sec in list(info[tab].keys()):
    #                 sec = str(sec).strip()
    #                 details[tab][sec] = {}
    #                 for dtl in info[tab][sec]:
    #                     for key in list(dtl.keys()):
    #                         details[tab][sec][str(key).strip()] = ' '.join(str(dtl[key]).replace('<br>', ' ').split())
    #     self.step.genInfo("Flow Detail Rest info: %s" % flows)
    #     return details
    #
    # def ping_iperf_abort(self,src_tg=None):
    #     """
    #     Kill all ping
    #     """
    #     self.step.genStep("Abort ping and iperf traffic in tg")
    #     src_tg.execute("pkill ping")
    #     src_tg.execute("pkill iperf")
    #
    # def send_asymmetric_flow(self,src_ip=None,dst_ip=None,tga=None,tgb=None,proto=None,dst_port=None,src_port=None):
    #     self.step.genStep("Send hping3 udp/tcp/icmp traffic")
    #     if proto=="tcp":
    #         cmd1 = "hping3 -S --flood -V -p 80 %s &" %(dst_ip)
    #         self.step.genStep(cmd1)
    #         tgb.execute(cmd1)
    #         time.sleep(5)
    #     elif proto=="udp":
    #         cmd1 = "iperf -s -u -p %s &" % ( dst_port )
    #         self.step.genStep(cmd1)
    #         tgb.execute(cmd1)
    #         time.sleep(5)
    #         cmd = "iperf -c %s -u -p %s -B %s:%s -t 1500 &" % (dst_ip, dst_port, src_ip, src_port)
    #         tga.execute(cmd)
    #         self.step.genStep(cmd)
    #     elif proto=="icmp":
    #         cmd="ping %s &"%(dst_ip)
    #         tga.execute(cmd)
    #         self.step.genStep(cmd)
    #
    # def setupDHCPRelay(self,json_data, interfaceNO, dhcpserver, policy, dhcprelay, enabled=True):
    #     self.step.genInfo("Configure DHCP Relay on Lan%s" % (interfaceNO))
    #     subinterfaceNO = 0
    #     #json_data = applianceGetBySp(RestURL.DEPLOYMENT, dhcprelay)
    #
    #     json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"] = {}
    #     json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["type"] = 'relay'
    #     json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"] = {}
    #     json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"]["dhcpserver"] = [dhcpserver]
    #     json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"]["option82"] = enabled
    #     json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"]["option82_policy"] = policy
    #     json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"] = {}
    #     json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["gw"] = []
    #     json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["prefix"] = "0.0.0.0/0"
    #     json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ipStart"] = "0.0.0.0"
    #     json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ipEnd"] = "0.0.0.0"
    #     json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ip_range"] = {}
    #     json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ip_range"][0] = {}
    #     json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ntpd"] = []
    #     json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["netbios"] = []
    #     json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["netbiosNodeType"] = "B"
    #     json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["dns"] = []
    #     json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["dns"] = []
    #     json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["failover"] = False
    #     json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["host"] = {}
    #     json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["options"] = {}
    #
    #     self.step.genInfo(json_data)
    #     validate = appliancePostBySp(RestURL.DEPLOYMENT_VALIDATE, json_data, dhcprelay)
    #     self.step.genInfo("%s" % validate)
    #     assert_true(not validate['err'])
    #     self.step.genInfo(json_data)
    #     ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, dhcprelay)
    #     self.step.genInfo(ret)
    #
    #     '''
    #     self.seg_id = self.get_segment_id(segment="Red")
    #     self.Update_vrf_deployment(self.sps[0], "lan0", self.seg_id)
    #     self.Update_vrf_deployment(self.sps[1], "lan0", self.seg_id)
    #     '''
    #
    # def verifyDHCPRelayConfigurationByCLI(self, dhcprelay, session_no = 1):
    #     self.step.genStep("Verify that DHCP Relay is enabled on the appliance successfully")
    #     session = self.spsessions[session_no]
    #     applianceCliToShell(session)
    #     time.sleep(10)
    #     response = session.execute("ps -ef | grep dhcrelay")
    #     self.step.genInfo(response)
    #
    #     applianceShellToCli(session)
    #
    #     for i in range(self.dhcpserverip.__len__()):
    #         assert_true(self.dhcpserverip[i] in response)
    #
    # def enableDHCPInterfaceOnTG(self, tg=None, interfaceNO=1):
    #     """
    #     Modify interface to enable dhcp client
    #     :param tg: tg connection
    #     :param interfaceNO: 1: eth1, 2: eth2
    #     :return:
    #     """
    #     self.step.genStep("Enable dhcp on tg interface!")
    #     ifcfg_eth_content = tg['tgsess'].execute("cat /etc/sysconfig/network-scripts/ifcfg-eth%d" % interfaceNO)
    #     ifcfg_eth_content_new = []
    #     for line in ifcfg_eth_content.splitlines():
    #         if "TYPE=" in line.upper() or "DEVICE=" in line.upper() or "HWADDR=" in line.upper() or "ONBOOT" in line.upper():
    #             ifcfg_eth_content_new.append(line)
    #     ifcfg_eth_content_new.append('BOOTPROTO="dhcp"')
    #
    #     # save default configuration to bak
    #     tg['tgsess'].execute(
    #         "mv -f /etc/sysconfig/network-scripts/ifcfg-eth%d /etc/sysconfig/network-scripts/ifcfg-eth%d.bak" % (
    #             interfaceNO, interfaceNO))
    #     tg['tgsess'].execute(
    #         "echo '%s' > /etc/sysconfig/network-scripts/ifcfg-eth%d" % ("\r".join(ifcfg_eth_content_new), interfaceNO))
    #     self.step.genInfo(ifcfg_eth_content_new)
    #     tg['tgsess'].execute("service network restarts")
    #     # tg['tgsess'].execute("ifdown eth%s" % interfaceNO)
    #     # tg['tgsess'].execute("ifup eth%s" % interfaceNO)
    #     response = tg['tgsess'].execute("ifconfig eth%s" % interfaceNO)
    #     self.step.genInfo(response)

    # def getTgMacAddress(self, tg, intf="eth1"):
    #     response = tg["tgsess"].execute("cat /etc/sysconfig/network-scripts/ifcfg-%s"%intf)
    #     #mac = re.findall(r'HWADDR="(.*)"', response)[0]
    #     mac = re.findall(r'HWADDR=(.*)\r\n', response)[0]
    #     self.step.genInfo("MAC: %s" % mac)
    #     return mac
    #
    #
    # def getMacAddress(self, tg, interface):
    #     tgConfig = []
    #     clear_tmp = tg['tgsess'].execute("")
    #     while clear_tmp != "":
    #         clear_tmp = tg['tgsess'].execute("")
    #         self.step.genInfo("clear_tmp:%s" % clear_tmp)
    #
    #     ifcfg_eth_content = tg['tgsess'].execute("cat /etc/sysconfig/network-scripts/ifcfg-eth%s" % interface)
    #     flag = 0
    #     while ifcfg_eth_content == "" and flag < 10:
    #         ifcfg_eth_content = tg['tgsess'].execute("cat /etc/sysconfig/network-scripts/ifcfg-eth%s" % interface)
    #         self.step.genInfo("ifcfg_eth_content:%s" % ifcfg_eth_content)
    #         flag += 1
    #     for line in ifcfg_eth_content.splitlines():
    #         if "HWADDR=" in line.upper():
    #             line = re.findall(r'HWADDR=(.*)', line)
    #             tgConfig.append(line)
    #     return str(tgConfig[0][0])
    #
    # def restoreDHCPConfiguration(self, configvlan=False, vlansp=""):
    #     self.step.genStep("Set dhcp relay on appliances to none.")
    #     for x in range(self.sps.__len__()):
    #         json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[x])
    #         flag = False
    #         self.subinterfaceNO = 0
    #         for i in range(2):
    #             if "dhcpd" in list(json_data["modeIfs"][i]["applianceIPs"][self.subinterfaceNO].keys()):
    #                 json_data["modeIfs"][i]["applianceIPs"][self.subinterfaceNO]["dhcpd"]["type"] = "none"
    #             flag = True
    #             index = 1
    #             while json_data["modeIfs"][i]["applianceIPs"].__len__() > index:
    #                 if "vlan" in json_data["modeIfs"][i]["applianceIPs"][index]:
    #                     # self.step.genInfo(json_data["modeIfs"][i]["applianceIPs"])
    #                     # json_data["modeIfs"][i]["applianceIPs"][index] = {}
    #                     del json_data["modeIfs"][i]["applianceIPs"][index]
    #                 else:
    #                     index += 1
    #
    #         self.step.genInfo(json_data)
    #         ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[x])
    #         self.step.genInfo(ret)
    #
    # def reboot_appliance(self):
    #     self.step.genStep("Reboot appliance")
    #     self.spsessions[1].execute('wr m')
    #     self.spsessions[1].execute('reboot')
    #     session.waitForAppliancesToReboot([self.spsessions[1]])
    #     time.sleep(50)
    #     self.spsessions[1] = ApplianceSession(self.sps[1])
    #
    # def verifyRelayFunctionalityOnClient(self,client_mac,interfaceName="eth1", release_req = False):
    #     # verify discover, offer, request, ack
    #     if release_req:
    #         self.step.genStep("From the LAN client initiate DHCP Discover message")
    #         dhcp_message = self.dhcpclient["tgsess"].execute(
    #             "/root/dhtest-master/dhtest -i %s -m  %s -r" % (interfaceName, client_mac))
    #         self.step.genInfo(dhcp_message)
    #         assert_true("DHCP release sent" in dhcp_message)
    #         assert_true(client_mac in dhcp_message)
    #         return True
    #     else:
    #         self.step.genStep("From the LAN client initiate DHCP Discover message")
    #         dhcp_message = self.dhcpclient["tgsess"].execute("/root/dhtest-master/dhtest -i %s -m  %s" %(interfaceName, client_mac))
    #         self.step.genInfo(dhcp_message)
    #         """
    #             DHCP discover sent	 - Client MAC : 00:0c:29:7a:c1:75
    #             DHCP offer received	 - Offered IP : <redacted-ip>
    #             DHCP request sent	 - Client MAC : 00:0c:29:7a:c1:75
    #             DHCP ack received	 - Acquired IP: <redacted-ip>
    #         """
    #
    #         assert_true("DHCP discover sent" in dhcp_message)
    #         assert_true("DHCP offer received" in dhcp_message)
    #         assert_true("DHCP request sent" in dhcp_message)
    #         assert_true("DHCP ack received" in dhcp_message)
    #         client_mac = []
    #         acquired_ip = []
    #         for line in dhcp_message.splitlines():
    #             mac = re.search(r'discover sent\t - Client MAC : (.*)', line)
    #             if mac:
    #                 client_mac.append(mac.group(1))
    #             ip = re.search(r'Acquired IP: (.*)', line)
    #             if ip:
    #                 acquired_ip.append(ip.group(1))
    #         clients = list(zip(acquired_ip, client_mac))
    #         return clients
    #
    #
    # def rebootAppliances(self,sess="all"):
    #     self.skip_errors = True
    #     self.step.genStep("Reboot appliance.")
    #
    #     for spsession in self.spsessions:
    #         spsession.execute("write memory")
    #         spsession.execute("reboot")
    #     assert_true(session.waitForAppliancesToReboot(self.spsessions, unreachableTimeout=1200, rebootTimeout=1200,
    #                                                   final_wait=60))
    #     list(map(lambda x: x.close(), self.spsessions))
    #     for sp in self.sp_names:
    #         self.sps.append(ApMgmGlobals.getApplianceByIndex(sp))
    #     #self.spsessions = [ApplianceSession(x) for x in self.sps]
    #     self.spsessions = [ApplianceSession(x) for x in self.sps]
    #     self.skip_errors = False
    #
    # def restoreInterfaces(self, spsessions, sps):
    #     """
    #     Restore interfaces on both appliances with init config
    #     spsessions: sessions for both appliances
    #     sp: nodes info for both appliances
    #     """
    #     for i,spsession in enumerate(spsessions):
    #         cmds = [x for x in sps[i]['init_script'].split('\r\n') if 'system router' in x]
    #         list(map(lambda x: spsession.execute('no system router rtr%s' % x), list(range(1,5))))
    #         list(map(lambda x: spsession.execute(x), cmds))
    #         spsession.execute('write memory')
    #     time.sleep(60)
    #
    # def restoreTgNetwork(self):
    #     pass
    #
    # def teardown(self):
    #     try:
    #         self.step.genStep('Restore settings.')
    #         self.step.genInfo("Restore deployment for appliance.")
    #         self.step.genInfo(self.orig_deploymentjson)
    #         ret = appliancePost(RestURL.DEPLOYMENT, self.orig_deploymentjson)
    #         self.step.genInfo("%s" % ret)
    #         self.step.genStep("Restore TG network.")
    #         self.dhcpclient['tgsess'].execute(
    #             'yes | cp /etc/sysconfig/network-scripts/ifcfg-eth1.bak /etc/sysconfig/network-scripts/ifcfg-eth1')
    #         self.dhcpclient['tgsess'].execute('service network restart')
    #         list(map(lambda x: x.close(), self.spsessions))
    #         clearAllTgInfos(self.tgs)
    #         # Re-apply the original overlay settings
    #         self.restoreInterfaces(self.spsessions, self.sps)
    #     except Exception as e:
    #         self.step.genWarning("Exception: %s" % e)