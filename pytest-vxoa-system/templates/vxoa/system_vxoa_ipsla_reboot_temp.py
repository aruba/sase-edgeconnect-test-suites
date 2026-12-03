import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from testsuites.system.common.system_helpers import DhcpHelpers
import re

class SystemVxoaIPSLARebootTemp(unittest.TestCase):
    """
    author: rbaranwal
    """
    #Overload the 'init' method to initialize or change variable
    def init(self):
        pass
        #Overload the 'after' method for some special cases
    def after(self):
        pass

    def before(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tgs_info = createSpecificTgInfos(['tga', 'tgb'])
        self.tga = self.tgs_info[0]  # Traffic Generator A
        self.tgb = self.tgs_info[1]  # Traffic Generator B
        self.route_sess = self.tgb['tgsess']
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.sp = self.sps[0]
        self.spsession = self.spsessions[0]
        self.wanemsession = createWanemCliSession()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.loopbackint = self.drive_data['loopbacks'][0]
        loopbackipmask = self.drive_data['loopbacks'][1]
        self.loopbackip = loopbackipmask.split("/")[0]
        self.loopbackmask = loopbackipmask.split("/")[1]
        self.loopbackzone = self.drive_data['loopbacks'][2]
        self.defaultlabels = {
            "wan": {"1": {"name": "MPLS", "active": True}, "2": {"name": "Internet", "active": True},
                    "3": {"name": "LTE", "active": True}},
            "lan": {"4": {"name": "Voice", "active": True}, "5": {"name": "Data", "active": True}}
        }
        self.source_interface_label = 'customlabel'
        self.source_interface_label_index = '6'
        self.src_interface = "lo11"
        self.new_Label = {
            "wan": {"1": {"name": "MPLS", "active": True}, "2": {"name": "Internet", "active": True}, "3": {"name": "LTE", "active": True}},
            "lan": {"4": {"name": "Voice","active": True}, "5": {"name": "Data", "active": True}, self.source_interface_label_index: {"name": self.source_interface_label, "active": True}}
            }
        self.interval = None
        self.destination = None
        self.monitor_interface = None
        self.monitor_type = 'port-monitor'
        self.ipsla_interface = "wan2"
        self.metric_comb = "metric-or"
        self.ipsla_source = "interface"
        self.ipsla_url = self.tb_para['TG2_DPIP']
        self.remote_ip = self.tb_para['TG2_DPIP']
        self.ipsla_state_expected = "Up"
        self.expected_alarm = 1
        self.reach_thresh = ["3", "20"]
        self.loss_thresh = ["0", "0"]
        self.rtt_thresh = ["0", "0"]
        self.updown_thresh = ["2", "3"]
        self.http_ipsla_manager = "MGR_http-monitor_2"
        self.http_opr_monitor = "OPR_http-monitor_3"
        self.ip_ipsla_manager = "MGR_ip-monitor_5"
        self.ip_opr_monitor = "OPR_ip-monitor_6"
        self.testbed_eth0_gateway = (lab_credentials.get('ip_2258'))

        self.init()


    def enableSubnetSharing(self, sps=None, add_local_lan=True, add_local_wan=True, add_local_metric=0, rtmap_to_subshare="default_rtmap_to_subsh",
                                     add_local_communities=False, local_communities="", local_asn_filter=False):
        self.step.genStep("Enabling Subnet sharing for all SPs")
        if sps is None:
            sps = self.sps
        self.beyond901 = compareApplianceVersion(self.spsession, "9.0.1")
        if self.beyond901:
            subnet_data = {"auto_subnet": {"self": True, "vrf": { "0" : {"add_local_lan": True, "add_local_wan": True, "add_local_metric": add_local_metric,
                            "rtmap_to_subshare": "default_rtmap_to_subsh", "add_local_communities": add_local_communities,
                            "local_communities": local_communities, "local_asn_filter": local_asn_filter}}}}
        else:
            subnet_data = {"auto_subnet": {"self": True, "add_local_lan": True, "add_local_wan": True, "add_local_metric": add_local_metric,
                            "rtmap_to_subshare": "default_rtmap_to_subsh", "add_local_communities": add_local_communities,
                            "local_communities": local_communities, "local_asn_filter": local_asn_filter}}
        list(map(lambda x: appliancePostBySp(RestURL.SYSTEM, subnet_data, x), sps))
        self.step.genInfo("Subnet sharing enabled for all SPs")


    def addNewLabel(self):
        self.step.genStep('Add a new Label on orchestrator.')
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, self.new_Label)
        time.sleep(60)


    def delNewLabel(self, label=None):
        self.step.genStep('Delete the new Label on orchestration.')
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, self.defaultlabels)

    def verifyAddedLables(self):
        self.step.genStep("Verify that new labels synchronized to appliance")
        for i in range(30):
            deployment = applianceGet(RestURL.DEPLOYMENT)
            labels = self.parseLabels(deployment)
            if self.source_interface_label in list(labels.values()):
                return True
            else:
                time.sleep(3)
        return False

    def parseLabels(self, rest):
        results = {'': 'None'}
        for label in rest['sysConfig']['ifLabels']['lan']:
            results[label['id']] = label['name']
        for label in rest['sysConfig']['ifLabels']['wan']:
            results[label['id']] = label['name']
        self.step.genInfo('lables: %s' % results)
        return results

    def verifyTunnelsUpCount(self, spsessions, max_tun, loops=30, interval=15, passthroughinclude=False):
        # Verify tunnels are created and up - active
        # The number of "Up - Active" should be equal to the number of tunnels
        self.step.genStep("Verify tunnels are created and up/active.")
        for sess in spsessions:
            enough_tunnels = False
            for i in range(loops):
                sess.execute("no cli session paging enable")
                response = sess.execute("show tunnel summary")
                count1 = response.count("Up - Active")
                count2 = response.count(("0.0.0.0"))
                if passthroughinclude:
                    count = count1
                    logging.info("%s tunnels are created and up/active." % count)
                else:
                    count = count1 - count2
                    if count > 0:
                        logging.info("%s tunnels are created and up/active except passThrough tunnels." % count)
                    else:
                        logging.info("0 tunnels are created and up/active.")
                if count >= max_tun:
                    enough_tunnels = True
                    break
                time.sleep(interval)
            assert_true(enough_tunnels, "Expected number of up tunnels are not setup.")

    def overlaysSetupAndApply(self, ol=None, data=None, max_tun=2):
        self.step.genStep("Delete original tunnels")
        deleteTunnel(self.spsessions)
        if ol is None:
            self.ol = genRandomChar("alphabet", 8)
        else:
            self.ol = ol
        self.step.genStep("Add a new overlay '%s' and apply it to appliances." % self.ol)
        if data is None:
            lan_labels = self.gmsrest.getLANLabels()
            wan_labels = self.gmsrest.getWANLabels()
            data = {"name": self.ol, "match": {"interfaceLabel": lan_labels[self.drive_data['lan_labels'][0]]}, "useBackupOnBrownout": False,
                    "wanPorts": {"primary": [wan_labels[self.drive_data['wan_labels'][0]]],"backup": []},
                    "internetPolicy": {"policyList": ["local_breakout"],
                                       "localBreakout": {"primary": [wan_labels[self.drive_data['wan_labels'][1]]]}}}
        self.ol_id = self.gmsrest.addOverlay(data)
        self.step.genStep('Apply the overlay.')
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        self.step.genStep("Verify overlay(count:1)/underlay(count:1) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=max_tun, loops=60, passthroughinclude=False)
        self.step.genStep('Sleep 60 seconds.')
        time.sleep(60)

    def configIPSLAForPing(self, sp=None, ipsladata=None, tunnel=None, remote_ip=None, timeout="10", interval="30", interface=None, updown_thresh=None, upaction='def-alarm', downaction='alarm', samp_window="30", loss_thresh=None, rtt_thresh=None, metric_comb='metric-or', source='tunnel', use_srclabel=False, use_sourceport=True):
        self.step.genStep('Add IP SLA rule for Ping monitor on appliance.')
        if sp is None:
            sp = self.sp
        if tunnel is None:
            tunnel = self.ol_tunnel
        if interface is None:
            interface = self.src_interface
        if remote_ip is None:
            remote_ip = self.remote_ip
        if updown_thresh is None:
            updown_thresh = self.updown_thresh
        if loss_thresh is None:
            loss_thresh = self.loss_thresh
        if rtt_thresh is None:
            rtt_thresh = self.rtt_thresh
        if metric_comb is None:
            metric_comb = self.metric_comb

        if ipsladata is None:
            ipsladata = {
                self.ip_ipsla_manager: {
                    "mgrName": self.ip_ipsla_manager,
                    "operation": {
                        self.ip_opr_monitor: {
                            "type": "ip-monitor",
                            "ip-monitor-ip": remote_ip,
                            "ka": 1,
                            "sample-int": samp_window,
                            "up-thresh": updown_thresh[0],
                            "dn-thresh": updown_thresh[1],
                            "loss-up-thresh": loss_thresh[0],
                            "loss-dn-thresh": loss_thresh[1],
                            "rtt-up-thresh": rtt_thresh[0],
                            "rtt-dn-thresh": rtt_thresh[1],
                            "metric-combination": metric_comb
                        }
                    },
                    "upAction": upaction,
                    "downAction": downaction,
                    "enable": True,
                    "enabeStr": "Yes",
                    "comment": "",
                    "interval": interval,
                    "gms_marked": False
                }
            }
        if source == 'tunnel':
            ipsladata[self.ip_ipsla_manager]['operation'][self.ip_opr_monitor]['tunnel-name'] = tunnel
            if use_srclabel:
                ipsladata[self.ip_ipsla_manager]['operation'][self.ip_opr_monitor]['src-port-label'] = self.source_interface_label
            elif use_sourceport:
                ipsladata[self.ip_ipsla_manager]['operation'][self.ip_opr_monitor]['src-port-name'] = interface
        elif source == 'interface':
            ipsladata[self.ip_ipsla_manager]['operation'][self.ip_opr_monitor]['port-name'] = interface

        self.step.genInfo(ipsladata)
        appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, ipsladata, sp)
        time.sleep(10)

    def configIPSLAForHttp(self, sp=None, ipsladata=None, tunnel=None, url=None, timeout="10", interval="1", interface=None, updown_thresh=None, upaction='def-alarm', downaction='alarm', samp_window="30", loss_thresh=None, rtt_thresh=None, metric_comb='metric-or', source='tunnel', use_srclabel=False, use_sourceport=True):
        self.step.genStep('Add IP SLA rule for HTTP monitor on appliance.')
        if sp is None:
            sp = self.sp
        if tunnel is None:
            tunnel = self.ol_tunnel
        if interface is None:
            interface = self.src_interface
        if url is None:
            url=self.ipsla_url
        if updown_thresh is None:
            updown_thresh = self.updown_thresh
        if loss_thresh is None:
            loss_thresh = self.loss_thresh
        if rtt_thresh is None:
            rtt_thresh = self.rtt_thresh
        if metric_comb is None:
            metric_comb = self.metric_comb
        if ipsladata is None:
            ipsladata = {
                self.http_ipsla_manager: {
                    "mgrName": self.http_ipsla_manager,
                    "operation": {
                        "OPR_http-monitor_3": {
                            "type": "http-monitor",
                            "http-monitor-url": url,
                            "http-timeout": 20,
                            "ka": 90,
                            "sample-int": samp_window,
                            "up-thresh": updown_thresh[0],
                            "dn-thresh": updown_thresh[1],
                            "loss-up-thresh": loss_thresh[0],
                            "loss-dn-thresh": loss_thresh[1],
                            "rtt-up-thresh": rtt_thresh[0],
                            "rtt-dn-thresh": rtt_thresh[1],
                            #"src-port-label": self.source_interface_label_index,
                            "metric-combination": metric_comb

                        }
                    },
                    "upAction": upaction,
                    "downAction": downaction,
                    "enable": True,
                    "enabeStr": "Yes",
                    "comment": "",
                    "interval": 60,
                    "gms_marked": False
                }
            }
        if source == 'tunnel':
            ipsladata[self.http_ipsla_manager]['operation'][self.http_opr_monitor]['tunnel-name'] = tunnel
            if use_srclabel:
                ipsladata[self.http_ipsla_manager]['operation'][self.http_opr_monitor]['src-port-label'] = self.source_interface_label
            elif use_sourceport:
                ipsladata[self.http_ipsla_manager]['operation'][self.http_opr_monitor]['src-port-name'] = interface
        elif source == 'interface':
            ipsladata[self.http_ipsla_manager]['operation'][self.http_opr_monitor]['port-name'] = interface

        self.step.genInfo(ipsladata)
        appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, ipsladata, sp)
        time.sleep(10)

    def getIPTrackingStatus(self):
        match=0
        sess = self.spsession
        response = sess.execute("show ip-tracking manager")
        lines = response.splitlines()
        for line in lines:
            if self.ipsla_manager in line:
                match = 1
            if "Oper Status" in line and match:
                status = ''.join(line.split(':')[1:]).strip()
                return status
        return

    def getIPTrackingDebugStatus(self):
        status = dict()
        monitor_ip = ''
        sess = self.spsession
        cmd = 'sh ip-tracking ipsla-ip-debug'
        response = sess.execute(cmd)
        lines = response.splitlines()
        for line in lines[1:]:
            if 'IP address(IPv4)' in line:
                monitor_ip = line.split(':')[1].strip()
                status[monitor_ip] = dict()
            else:
                status[monitor_ip][line.split(':')[0].strip()] = ':'.join(line.split(':')[1:]).strip()
        return status

    def getHTTPTrackingDebugStatus(self):
        status = dict()
        url = ''
        sess = self.spsession
        cmd = 'sh ip-tracking ipsla-http-debug'
        response = sess.execute(cmd)
        lines = response.splitlines()
        for line in lines[1:]:
            if line.split(':')[0].strip() == 'URL':
                url = line.split(':')[1].strip()
                url = re.sub(r'\s*\(.*\)\s*','',url)
                status[url] = dict()
            else:
                status[url][line.split(':')[0].strip()] = ':'.join(line.split(':')[1:]).strip()
        return status


    def checkIPSLAState(self, loop=60, expected=None):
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


    def reboot(self):
        self.spsession.execute("en")
        self.spsession.execute("conf t")
        self.spsession.execute("wr mem")
        self.spsession.execute("reboot noconfirm")
        session.waitForAppliancesToReboot([self.spsession])
        self.step.genStep("Wait 60 seconds to reboot" )
        time.sleep(60)
        self.spsession.close()
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.spsession = self.spsessions[0]



    def configureIPSLA(self, monitor_type=None, use_sourceport=True, use_srclabel=False):
        if monitor_type is None:
            monitor_type = self.monitor_type
        if monitor_type == 'ip-monitor':
            self.ipsla_manager = self.ip_ipsla_manager
            self.configIPSLAForPing(use_sourceport=use_sourceport, use_srclabel=use_srclabel)
        elif monitor_type == 'http-monitor':
            self.ipsla_manager = self.http_ipsla_manager
            self.configIPSLAForHttp(use_sourceport=use_sourceport, use_srclabel=use_srclabel)
        time.sleep(20)

    def deleteIPSLARule(self, manager=None, sp=None):
        self.step.genStep('Delete IPSLA rule')
        if manager is None:
            manager = self.ipsla_manager
        if sp is None:
            sp = self.sp
        url = RestURL.IPSLA_CONFIG_MANAGERS + "/" + manager
        applianceRestDeleteBySp(url,sp)

    def addLoopbackInterface(self, sp=None, interface=None, ip=None, mask=None, label_index=None, zone_id="0", loopback_data=None):
        if sp is None:
            sp = self.sp
        if interface is None:
            interface = self.loopbackint.strip()
        if ip is None:
            ip = self.loopbackip.strip()
        if mask is None:
            mask = int(self.loopbackmask.strip())
        if label_index is None:
            label_index = self.source_interface_label_index
        if loopback_data is None:
            #loopback_data = {interface:{"admin": True, "ipaddr": ip, "nmask": int(mask), "label": label_index, "zone":zone_id}}
            loopback_data = {interface:{"admin":True,"ipaddr":ip,"nmask":mask,"label":label_index,"zone":int(zone_id)}}
        self.step.genInfo(str(loopback_data))
        appliancePostBySp(RestURL.LOOPBACK, loopback_data, sp)
        time.sleep(30)
        self.step.genInfo("Loopback interface added on appliance")

    def remove_loopback(self, sps=None, interface=None):
        self.step.genStep('Deleting Configured loopback ip')
        if sps is None:
            sps = self.sps
        if interface is None:
            interface = self.loopbackint
        list(map(lambda x: applianceRestDeleteBySp(RestURL.LOOPBACK+"/%s" % interface, x), sps))

    def shutdownInterface(self):
        self.step.genStep('Shut down interface on eth1 of wanem')
        interfaceDownCmd = 'ifdown eth1'
        self.step.genInfo(interfaceDownCmd)
        self.wanemsession.execute(interfaceDownCmd)
        self.oper_status = 'Down'
        self.step.genInfo('Wait 30 seconds.')
        time.sleep(30)

    def upInterface(self, wait_time=30):
        self.step.genStep('Up interface on eth1 of wanem')
        interfaceUpCmd = 'ifup eth1'
        self.step.genInfo(interfaceUpCmd)
        self.wanemsession.execute(interfaceUpCmd)
        self.oper_status = 'Up'
        self.step.genInfo('Wait %s seconds.' % wait_time)
        time.sleep(wait_time)

    def checkalarm(self, sp=None, name=None, alarm_expected=False):
        self.step.genStep("Check Alarm")
        alarms = []
        if sp is None:
            sp = self.sp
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

    def getTunnelInfo(self, spsession):
        """
        Get Tunnel information from appliance cli
        spsession: session connected to appliance
        return: a dict of tunnel data
        """
        spsession.execute("no cli session paging enable")
        response = spsession.execute("show tunnel")
        tunnel = {}
        if not re.findall(r'Tunnel(.*)state', response):
            return tunnel
        tunnel['name'] = re.findall(r'Tunnel(.*)state', response)[0].strip()
        response = response.split('\n')
        for item in response:
            items = item.split(':')
            if len(items) == 2 and items[0].strip() not in list(tunnel.keys()):
                tunnel[items[0].strip()] = items[1].strip()
            else:
                continue
        logging.info("Tunnel %s info: \n%s" % (tunnel['name'], tunnel))
        return tunnel

    def getFlowsRest(self, ports=None, protocol=None, sp=None, src_ip=None, dst_ip=None, dst_domain=None, ended_flow=False, end_time='5m'):
        """
        Verify count for flow with specified src/dst ips and port is as expected.
        """
        if src_ip is None:
            src_ip = self.src_ip
        if dst_ip is None and dst_domain is None:
            dst_ip = self.dst_ip
        if sp is None:
            sp = self.sp


        self.step.genInfo("Verifying flows generated(src: %s, dst:%s, ports: %s)." % (src_ip, dst_ip, ports))
        if ended_flow:
            assert end_time in ["5m","1hr","4hr", "24hr"], "end time should be a value from 5m,1hr,4hr or 24hr"
            flows_rest = applianceGetBySp(RestURL.ENDED_FLOWS % end_time, sp)['flows']
        else:
            flows_rest = applianceGetBySp(RestURL.FLOWS, sp)['flows']
        self.step.genInfo(flows_rest)
        self.flows = []
        if ports is None:
            if dst_domain is None:
                self.flows += [x for x in flows_rest if sorted([src_ip, dst_ip]) == sorted([x[9], x[16]])]
            else:
                self.flows += [x for x in flows_rest if sorted([src_ip, dst_domain]) == sorted([x[9], x[45]])]
        else:
            if dst_domain is None:
                for port in ports:
                    self.flows += [x for x in flows_rest if port in [str(x[10]), str(x[17])] and sorted([src_ip, dst_ip]) == sorted(
                            [x[9], x[16]])]
            else:
                for port in ports:
                    self.flows += [x for x in flows_rest if port in [str(x[10]), str(x[17])] and sorted([src_ip, dst_domain]) == sorted(
                            [x[9], x[45]])]
        if protocol != None:
            self.flows = [x for x in self.flows if protocol == x[26]]

    def configureRoute(self, status = True):
        if status:
            self.route_sess.execute("route add default gw %s" % self.testbed_eth0_gateway)
            self.route_sess.execute("echo 1 > /proc/sys/net/ipv4/ip_forward")

            res = self.route_sess.execute("iptables -L -t nat -nv")
            if "MASQUERADE" in res:
                pass
            else:
                self.route_sess.execute("iptables -t nat -A POSTROUTING -o eth0 -j MASQUERADE")
        else:
            self.route_sess.execute("echo 0 > /proc/sys/net/ipv4/ip_forward")
            self.route_sess.execute("route del default gw %s" % self.testbed_eth0_gateway)

