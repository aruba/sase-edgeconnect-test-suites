from testsuites.system.common.system_helpers import FlowsHelpers, DhcpHelpers
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
import base64
import lab_credentials
import sys
import session

class SystemVxoaIPSLAPhase2Temp(FlowsHelpers,DhcpHelpers, unittest.TestCase):
    """
    Steps of this template:
    1. Create Third party tunnel
    2. Set IP SLA rule
    3. Introduce delay or loss in ipsla path if required
    4. Shut down interface and check ipsla state if required
    5. Check ipsla action if required

    author: Subhasish Rath
    """
    # Overload the 'init' method to initialize or change variable
    def init(self):
        self.tgs_name = ['autofeat3-tgc', 'autofeat3-tga', 'autofeat3-tge']
        self.monitor_type = 'port-monitor'
        self.ipsla_interface = "wan2"
        self.metric_comb = "metric-or"
        self.ipsla_source = "interface"
        self.ipsla_url = self.drive_data['ipsla_url'][0]
        self.ipsla_state_expected = "Up"
        self.expected_alarm = 1
        self.reach_thresh = ["3", "20"]
        self.loss_thresh = ["10", "10"]
        self.rtt_thresh = ["10", "10"]
        self.reach_thresh2 = ["3", "20"]
        self.loss_thresh2 = ["10", "10"]
        self.rtt_thresh2 = ["10", "10"]
        self.delay = "5"
        self.loss = "5"
        self.delayloss_int = ['eth5', 'eth6']
        self.remote_ip = self.drive_data['ipsla_remote_address'][0]


    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.step.genStep("Started Initial setup")
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.gms_rest = GmsRest()
        self.ipsla_thirdparty_tunnel = self.drive_data['tunnel'][0]
        self.passthrough_tunnel = "Passthrough_MPLS2_wan2"
        self.vti = self.drive_data['vti'][0]
        vti_ip_mask = self.drive_data['vti'][1]
        self.vti_ip = vti_ip_mask.split("/")[0]
        self.vti_mask = vti_ip_mask.split("/")[1]
        self.remote_as = self.drive_data['bgp'][0]
        self.remote_vti_ip = self.drive_data['bgp'][1]
        self.rtr_id = self.drive_data['bgp'][2]
        self.expected_action = "alarm"
        self.up_action_dict = {'alarm': 'def-alarm', 'tunnel': {'UP_ACTION_tun-up_5': {'type': "tun-up", 'tun-alias': self.ipsla_thirdparty_tunnel}}, 'passtunnel': {'UP_ACTION_tun-up_7': {'type': "tun-up", 'tun-alias': self.passthrough_tunnel}}, 'bgp': {'UP_ACTION_tun-up_5': {'type': "tun-up", 'tun-alias': self.ipsla_thirdparty_tunnel}}}
        self.down_action_dict = {'alarm': 'alarm', 'tunnel': {'DN_ACTION_tun-dn_4': {'type': "tun-dn", 'tun-alias': self.ipsla_thirdparty_tunnel}}, 'passtunnel': {'DN_ACTION_tun-dn_6': {'type': "tun-dn", 'tun-alias': self.passthrough_tunnel}}, 'bgp': {'DN_ACTION_tun-dn_4': {'type': "tun-dn", 'tun-alias': self.ipsla_thirdparty_tunnel}}}
        self.ipsla_interval = "10"
        self.remote_device_interface = "eth1"
        self.ipsla_manager_dict = {"port-monitor":"MGR_port-monitor_2", "ip-monitor":"MGR_ip-monitor_2", "http-monitor":"MGR_http-monitor_2"}
        self.changed_multiple_ipsla_state_expected = {"MGR_port-monitor_2" : "Up", "MGR_ip-monitor_2" : "Up", "MGR_http-monitor_2": "Up", "MGR_ip-monitor_3" : "Up", "MGR_ip-monitor_4" : "Up"}
        self.multiple_ipsla_state_expected = {"MGR_port-monitor_2" : "Down", "MGR_ip-monitor_2" : "Down", "MGR_http-monitor_2": "Down", "MGR_ip-monitor_3" : "Down", "MGR_ip-monitor_4" : "Down"}
        self.multiple_ipsla_combination = "inthttp"
        self.tunnel_source = self.drive_data['tunnel_src_dest'][0]
        self.tunnel_dest = self.drive_data['tunnel_src_dest'][1]
        self.expected_tunnel_state = "Down"
        self.expected_bgp_state = "Down"
        self.ipsla_manager_list = ["MGR_http-monitor_2", "MGR_port-monitor_2"] # this is required for multiple ipsla config
        self.int_state = "up"
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.wanem_ip = self.tb_params['WANEM_DPIP3']
        self.sp_datapath_ip = self.tb_params['SP3_APPIP']
        self.wanem_session = session.Wan_Emulator(ApMgmGlobals.getTestbed().WEs()[0])
        self.sps = ApMgmGlobals.getallAppliance()
        self.allspsessions = []
        self.spsession = {}
        for sp in self.sps:
            app_sess = ApplianceSession(sp)
            self.allspsessions.append(app_sess)
            self.spsession[sp['name']] = app_sess
        self.step.genStep("Testcase specific initialization started")
        self.sp = self.sps[2]
        self.init()  # Testcase specific init will override this
        self.up_action = self.up_action_dict[self.expected_action]
        self.down_action = self.down_action_dict[self.expected_action]
        self.ipsla_manager = self.ipsla_manager_dict[self.monitor_type]
        self.step.genStep("Testcase specific initialization done")
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.src_sess = self.tgs[0]['tgsess']
        self.src_ip = self.tgs[0]['datapath_ip']
        dst = self.tgs[2]
        self.dst_ip = dst['datapath_ip']
        self.step.genStep("Completed Initial setup")

    def configIPSLA(self, monitor_type=None, combination=None):
        if monitor_type is None:
            monitor_type = self.monitor_type
        if combination is None:
            combination = self.multiple_ipsla_combination
        if monitor_type == 'port-monitor':
            self.configIPSLAForInterface()
        elif monitor_type == 'ip-monitor':
            self.configIPSLAForPing()
        elif monitor_type == 'http-monitor':
            self.configIPSLAForHttp()
        elif monitor_type == 'multiple':
            if combination == "pingping":
                self.configMultipleIPSLAForPing()
            elif combination == "inthttp":
                self.configIPSLAForInterfaceAndHttp()
            time.sleep(20)

    def configIPSLAForInterface(self, sp=None, ipsladata=None, interface=None, upaction=None, downaction=None, interval=None):
        self.step.genStep('Add IP SLA rule for Interface monitor on appliance.')
        if sp is None:
            sp = self.sp
        if interface is None:
            interface = self.ipsla_interface
        if upaction is None:
            upaction = self.up_action
        if downaction is None:
            downaction = self.down_action
        if interval is None:
            interval = self.ipsla_interval
        if ipsladata is None:
            ipsladata = {
                    self.ipsla_manager: {
                        "operation": {
                            "OPR_port-monitor_3": {
                                "type": "port-monitor",
                                "port-name": interface
                            }
                        },
                        "upAction": upaction,
                        "downAction": downaction,
                        "enable": 'true',
                        "comment": "",
                        "interval": interval,
                        "gms_marked": 'false'
                    }
            }
        appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, ipsladata, sp)

    def configIPSLAForPing(self, sp=None, ipsladata=None, source=None, remote_ip=None, samp_window="30", ping_interval="1", reachability_thresh=None, loss_thresh=None, rtt_thresh=None, metric_comb=None, interface=None, tunnel=None, upaction=None, downaction=None, interval=None):
        self.step.genStep('Add IP SLA rule for Ping monitor on appliance.')
        if sp is None:
            sp = self.sp
        if remote_ip is None:
            remote_ip = self.remote_ip
        if reachability_thresh is None:
            reachability_thresh = self.reach_thresh
        if loss_thresh is None:
            loss_thresh = self.loss_thresh
        if rtt_thresh is None:
            rtt_thresh = self.rtt_thresh
        if metric_comb is None:
            metric_comb = self.metric_comb
        if tunnel is None:
            tunnel = self.ipsla_thirdparty_tunnel
        if interval is None:
            interval = self.ipsla_interval
        if interface is None:
            interface = self.ipsla_interface
        if source is None:
            source = self.ipsla_source
        if upaction is None:
            upaction = self.up_action
        if downaction is None:
            downaction = self.down_action
        if ipsladata is None:
            if source == "interface":
                ipsladata = {
                    self.ipsla_manager: {
                        "operation": {
                            "OPR_ip-monitor_3": {
                                "type": "ip-monitor",
                                "ip-monitor-ip": remote_ip,
                                "ka": ping_interval,
                                "sample-int": samp_window,
                                "up-thresh": reachability_thresh[0],
                                "dn-thresh": reachability_thresh[1],
                                "loss-up-thresh": loss_thresh[0],
                                "loss-dn-thresh": loss_thresh[1],
                                "rtt-up-thresh": rtt_thresh[0],
                                "rtt-dn-thresh": rtt_thresh[1],
                                "port-name": interface,
                                "metric-combination": metric_comb
                            }
                        },
                        "upAction": upaction,
                        "downAction": downaction,
                        "enable": "true",
                        "comment": "",
                        "interval": interval,
                        "gms_marked": "false"
                    }
                }
            elif source == "tunnel":
                ipsladata = {
                    self.ipsla_manager: {
                        "operation": {
                            "OPR_ip-monitor_6": {
                                "type": "ip-monitor",
                                "ip-monitor-ip": remote_ip,
                                "ka": ping_interval,
                                "sample-int": samp_window,
                                "src-port-name": interface,
                                "up-thresh": reachability_thresh[0],
                                "dn-thresh": reachability_thresh[1],
                                "loss-up-thresh": loss_thresh[0],
                                "loss-dn-thresh": loss_thresh[1],
                                "rtt-up-thresh": rtt_thresh[0],
                                "rtt-dn-thresh": rtt_thresh[1],
                                "tunnel-name": tunnel,
                                "metric-combination": metric_comb
                            }
                        },
                        "upAction": upaction,
                        "downAction": downaction,
                        "enable": "true",
                        "comment": "",
                        "interval": interval,
                        "gms_marked": "false"
                    }
                }
        appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, ipsladata, sp)

    def configIPSLAForHttp(self, sp=None, ipsladata=None, source=None, url=None, timeout="10", http_interval="1", interface=None, tunnel=None, updown_thre=["2","3"], upaction=None, downaction=None, interval=None, samp_window="300", loss_thresh=None, rtt_thresh=None, metric_comb=None):
        self.step.genStep('Add IP SLA rule for HTTP monitor on appliance.')
        if sp is None:
            sp = self.sp
        if tunnel is None:
            tunnel = self.ipsla_thirdparty_tunnel
        if interval is None:
            interval = self.ipsla_interval
        if interface is None:
            interface = self.ipsla_interface
        if source is None:
            source = self.ipsla_source
        if upaction is None:
            upaction = self.up_action
        if downaction is None:
            downaction = self.down_action
        if url is None:
            url=self.ipsla_url
        if loss_thresh is None:
            loss_thresh = self.loss_thresh
        if rtt_thresh is None:
            rtt_thresh = self.rtt_thresh
        if metric_comb is None:
            metric_comb = self.metric_comb
        if ipsladata is None:
            if source == "interface":
                ipsladata = {
                    self.ipsla_manager: {
                        "operation": {
                          "OPR_http-monitor_3": {
                            "type": "http-monitor",
                            "http-monitor-url": url,
                            "http-timeout": timeout,
                            "ka": http_interval,
                            "up-thresh": updown_thre[0],
                            "dn-thresh": updown_thre[1],
                            "port-name": interface,
                            "loss-up-thresh": loss_thresh[0],
                            "loss-dn-thresh": loss_thresh[1],
                            "rtt-up-thresh": rtt_thresh[0],
                            "rtt-dn-thresh": rtt_thresh[1],
                            "metric-combination": metric_comb,
                            "sample-int": samp_window
                          }
                        },
                        "upAction": upaction,
                        "downAction": downaction,
                        "enable": "true",
                        "comment": "",
                        "interval": interval,
                        "gms_marked": "false"
                    }
                }
            elif source == "tunnel":
                ipsladata = {
                    self.ipsla_manager: {
                        "operation": {
                          "OPR_http-monitor_3": {
                            "type": "http-monitor",
                            "http-monitor-url": url,
                            "http-timeout": timeout,
                            "ka": http_interval,
                            "up-thresh": updown_thre[0],
                            "dn-thresh": updown_thre[1],
                            "tunnel-name": tunnel,
                            "src-port-name": interface,
                            "loss-up-thresh": loss_thresh[0],
                            "loss-dn-thresh": loss_thresh[1],
                            "rtt-up-thresh": rtt_thresh[0],
                            "rtt-dn-thresh": rtt_thresh[1],
                            "metric-combination": metric_comb,
                            "sample-int": samp_window
                          }
                        },
                        "upAction": upaction,
                        "downAction": downaction,
                        "enable": "true",
                        "comment": "",
                        "interval": interval,
                        "gms_marked": "false"
                    }
                }
        appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, ipsladata, sp)

    def configMultipleIPSLAForPing(self, sp=None, ipsladata=None, source=None, remote_ip=None, samp_window="30", ping_interval="1", reachability_thresh=None, loss_thresh=None, rtt_thresh=None, reachability_thresh2=None, loss_thresh2=None, rtt_thresh2=None, metric_comb=None, interface=None, tunnel=None, upaction=None, downaction=None, interval=None):
        self.step.genStep('Add IP SLA rule for Ping monitor on appliance.')
        if sp is None:
            sp = self.sp
        if remote_ip is None:
            remote_ip = self.remote_ip
        if reachability_thresh is None:
            reachability_thresh = self.reach_thresh
        if reachability_thresh2 is None:
            reachability_thresh2 = self.reach_thresh2
        if loss_thresh is None:
            loss_thresh = self.loss_thresh
        if loss_thresh2 is None:
            loss_thresh2 = self.loss_thresh2
        if rtt_thresh is None:
            rtt_thresh = self.rtt_thresh
        if rtt_thresh2 is None:
            rtt_thresh2 = self.rtt_thresh2
        if metric_comb is None:
            metric_comb = self.metric_comb
        if tunnel is None:
            tunnel = self.ipsla_thirdparty_tunnel
        if interval is None:
            interval = self.ipsla_interval
        if interface is None:
            interface = self.ipsla_interface
        if source is None:
            source = self.ipsla_source
        if upaction is None:
            upaction = self.up_action
        if downaction is None:
            downaction = self.down_action
        if ipsladata is None:
            if source == "interface":
                ipsladata = {
                    self.ipsla_manager_list[0]: {
                        "operation": {
                            "OPR_ip-monitor_4": {
                                "type": "ip-monitor",
                                "ip-monitor-ip": remote_ip,
                                "ka": ping_interval,
                                "sample-int": samp_window,
                                "up-thresh": reachability_thresh[0],
                                "dn-thresh": reachability_thresh[1],
                                "loss-up-thresh": loss_thresh[0],
                                "loss-dn-thresh": loss_thresh[1],
                                "rtt-up-thresh": rtt_thresh[0],
                                "rtt-dn-thresh": rtt_thresh[1],
                                "port-name": interface,
                                "metric-combination": metric_comb
                            }
                        },
                        "upAction": upaction,
                        "downAction": downaction,
                        "enable": "true",
                        "comment": "",
                        "interval": interval,
                        "gms_marked": "false"
                    },
                    self.ipsla_manager_list[1]: {
                        "operation": {
                            "OPR_ip-monitor_5": {
                                "type": "ip-monitor",
                                "ip-monitor-ip": remote_ip,
                                "ka": ping_interval,
                                "sample-int": samp_window,
                                "up-thresh": reachability_thresh2[0],
                                "dn-thresh": reachability_thresh2[1],
                                "loss-up-thresh": loss_thresh2[0],
                                "loss-dn-thresh": loss_thresh2[1],
                                "rtt-up-thresh": rtt_thresh2[0],
                                "rtt-dn-thresh": rtt_thresh2[1],
                                "port-name": interface,
                                "metric-combination": metric_comb
                            }
                        },
                        "upAction": upaction,
                        "downAction": downaction,
                        "enable": "true",
                        "comment": "",
                        "interval": interval,
                        "gms_marked": "false"
                    }

                }
            elif source == "tunnel":
                ipsladata = {
                    self.ipsla_manager_list[0]: {
                        "operation": {
                            "OPR_ip-monitor_4": {
                                "type": "ip-monitor",
                                "ip-monitor-ip": remote_ip,
                                "ka": ping_interval,
                                "sample-int": samp_window,
                                "up-thresh": reachability_thresh[0],
                                "dn-thresh": reachability_thresh[1],
                                "loss-up-thresh": loss_thresh[0],
                                "loss-dn-thresh": loss_thresh[1],
                                "rtt-up-thresh": rtt_thresh[0],
                                "rtt-dn-thresh": rtt_thresh[1],
                                "tunnel-name": tunnel,
                                "metric-combination": metric_comb,
                                "src-port-name": interface
                            }
                        },
                        "upAction": upaction,
                        "downAction": downaction,
                        "enable": "true",
                        "comment": "",
                        "interval": interval,
                        "gms_marked": "false"
                    },
                    self.ipsla_manager_list[1]: {
                        "operation": {
                            "OPR_ip-monitor_5": {
                                "type": "ip-monitor",
                                "ip-monitor-ip": remote_ip,
                                "ka": ping_interval,
                                "sample-int": samp_window,
                                "up-thresh": reachability_thresh2[0],
                                "dn-thresh": reachability_thresh2[1],
                                "loss-up-thresh": loss_thresh2[0],
                                "loss-dn-thresh": loss_thresh2[1],
                                "rtt-up-thresh": rtt_thresh2[0],
                                "rtt-dn-thresh": rtt_thresh2[1],
                                "tunnel-name": tunnel,
                                "metric-combination": metric_comb,
                                "src-port-name": interface
                            }
                        },
                        "upAction": upaction,
                        "downAction": downaction,
                        "enable": "true",
                        "comment": "",
                        "interval": interval,
                        "gms_marked": "false"
                    }
                }
        appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, ipsladata, sp)

    def configIPSLAForInterfaceAndHttp(self, sp=None, ipsladata=None, source=None, url=None, timeout="10", http_interval="1", interface=None, tunnel=None, updown_thre=["2","3"], upaction=None, downaction=None, interval=None,samp_window="300", loss_thresh=None, rtt_thresh=None, metric_comb=None):
        self.step.genStep('Add IP SLA rules for both Interface and HTTP monitor on appliance.')
        if sp is None:
            sp = self.sp
        if tunnel is None:
            tunnel = self.ipsla_thirdparty_tunnel
        if interval is None:
            interval = self.ipsla_interval
        if interface is None:
            interface = self.ipsla_interface
        if source is None:
            source = self.ipsla_source
        if upaction is None:
            upaction = self.up_action
        if downaction is None:
            downaction = self.down_action
        if url is None:
            url=self.ipsla_url
        if loss_thresh is None:
            loss_thresh = self.loss_thresh
        if rtt_thresh is None:
            rtt_thresh = self.rtt_thresh
        if metric_comb is None:
            metric_comb = self.metric_comb
        if ipsladata is None:
            if source == "interface":
                ipsladata = {
                    self.ipsla_manager_list[0]: {
                        "operation": {
                          "OPR_http-monitor_3": {
                            "type": "http-monitor",
                            "http-monitor-url": url,
                            "http-timeout": timeout,
                            "ka": http_interval,
                            "up-thresh": updown_thre[0],
                            "dn-thresh": updown_thre[1],
                            "port-name": interface,
                            "loss-up-thresh": loss_thresh[0],
                            "loss-dn-thresh": loss_thresh[1],
                            "rtt-up-thresh": rtt_thresh[0],
                            "rtt-dn-thresh": rtt_thresh[1],
                            "metric-combination": metric_comb,
                            "sample-int": samp_window
                          }
                        },
                        "upAction": upaction,
                        "downAction": downaction,
                        "enable": "true",
                        "comment": "",
                        "interval": interval,
                        "gms_marked": "false"
                    },
                    self.ipsla_manager_list[1]: {
                        "operation": {
                            "OPR_port-monitor_3": {
                                "type": "port-monitor",
                                "port-name": interface
                            }
                        },
                        "upAction": upaction,
                        "downAction": downaction,
                        "enable": 'true',
                        "comment": "",
                        "interval": interval,
                        "gms_marked": 'false'
                    }
                }
            elif source == "tunnel":
                ipsladata = {
                    self.ipsla_manager_list[0]: {
                        "operation": {
                          "OPR_http-monitor_3": {
                            "type": "http-monitor",
                            "http-monitor-url": url,
                            "http-timeout": timeout,
                            "ka": http_interval,
                            "up-thresh": updown_thre[0],
                            "dn-thresh": updown_thre[1],
                            "tunnel-name": tunnel,
                            "src-port-name": interface,
                            "loss-up-thresh": loss_thresh[0],
                            "loss-dn-thresh": loss_thresh[1],
                            "rtt-up-thresh": rtt_thresh[0],
                            "rtt-dn-thresh": rtt_thresh[1],
                            "metric-combination": metric_comb,
                            "sample-int": samp_window
                          }
                        },
                        "upAction": upaction,
                        "downAction": downaction,
                        "enable": "true",
                        "comment": "",
                        "interval": interval,
                        "gms_marked": "false"
                    },
                    self.ipsla_manager_list[1]: {
                        "operation": {
                            "OPR_port-monitor_3": {
                                "type": "port-monitor",
                                "port-name": interface
                            }
                        },
                        "upAction": upaction,
                        "downAction": downaction,
                        "enable": 'true',
                        "comment": "",
                        "interval": interval,
                        "gms_marked": 'false'
                    }
                }
        appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, ipsladata, sp)

    def checktunnelstate(self, expected=None, tunnel_type="thirdparty"):
        sess = self.allspsessions[2]
        if expected is None:
            expected = self.expected_tunnel_state
        if tunnel_type == "thirdparty":
            cmd = "show tunnel " + self.ipsla_thirdparty_tunnel + " brief"
        elif tunnel_type == "passthrough":
            cmd = "show tunnel " + self.passthrough_tunnel + " brief"
        response = sess.execute(cmd)
        lines = response.splitlines()
        for line in lines:
            if "Oper:" in line:
                fields_array = line.split(':')
                statusvalue = ''.join(fields_array[1:]).strip()
                break
        if "IP SLA Disabled" in statusvalue:
            status = "Down"
        else:
            status = "Up"
        assert_equal(status, expected, "Tunnel state is not changed as expected")

    def checkbgpstate(self, expected=None):
        sess = self.allspsessions[2]
        self.step.genStep("Check BGP state")
        self.step.genInfo("Waiting for BGP hold timer and hello interval to complete")
        cmd = "show bgp neighbors"
        for i in range(3):
            flag=0
            time.sleep(120) # BGP hello interval and hold time
            for i in range(10):
                response = sess.execute(cmd)
                self.step.genInfo(response)
                lines = response.splitlines()
                for line in lines:
                    if "Established" in line:
                        status = "Up"
                        flag=1
                        break
                    elif ("Connect" or "Idle") in line:
                        status = "Down"
                        flag=1
                        break
                if flag:
                    break
                time.sleep(3)
        assert_equal(status, expected, "BGP state is not changed as expected")

    def getIPTrackingStatus(self, multiple=False):
        sess = self.allspsessions[2]
        if not multiple:
            response = sess.execute("show ip-tracking manager")
            lines = response.splitlines()
            status = {}
            for line in lines:
                if ":" in line:
                    fields_array = line.split(':')
                    status[fields_array[0].strip()] = ''.join(fields_array[1:]).strip()

            return status
        else:
            response = sess.execute("show ip-tracking manager")
            lines = response.splitlines()
            ipsla_status = {}
            for line in lines:
                if "Manager" in line:
                    ipsla = line.split()[1].strip()
                if "Oper Status" in line:
                    status = ''.join(line.split(':')[1:]).strip()
                    ipsla_status[ipsla] = status
            return ipsla_status


    def checkIPSLAState(self, loop=20, expected=None, multiple=False, multiple_ipsla_state_expected=None):
        if not multiple:
            if expected is None:
                expected = self.ipsla_state_expected
            self.step.genStep('Verify Oper Status to be %s' % expected)
            for i in range(loop):
                self.step.genInfo('Loop [%s]----Verify Oper Status to be %s' % (i, expected))
                time.sleep(15)
                status = self.getIPTrackingStatus()
                if status['Oper Status'] == expected:
                    self.step.genInfo("Oper Status is %s as expected" % expected)
                    return
                else:
                    time.sleep(5)
            assert_true(False, "Status not changed as expected after multiple loops.")
        else:
            self.step.genStep('Verify Oper Status for multiple IPSLAs')
            if multiple_ipsla_state_expected is None:
                multiple_ipsla_state_expected = self.multiple_ipsla_state_expected
            for i in range(loop):
                self.step.genInfo('Loop [%s]----Verify Oper Status' % i)
                time.sleep(15)
                ipsla_status = self.getIPTrackingStatus(multiple=True)
                match_flag = False
                for item in list(ipsla_status.items()):
                    self.step.genInfo('Verify Oper Status of ipsla %s to be %s' % (item[0], item[1]))
                    if multiple_ipsla_state_expected[item[0]] == item[1]:
                        match_flag = True
                    else:
                        match_flag = False
                        break
                if not match_flag:
                    time.sleep(5)
                else:
                    break
            assert_equal(match_flag, True, "Status not changed as expected after multiple loops.")

    def shutdownInterfaceForPort(self, int=None):
        sess = self.allspsessions[2]
        if int is None:
            int = self.ipsla_interface
        self.step.genStep('Shut down interface')
        interfaceDownCmd = 'interface %s shutdown' % int
        sess.execute(interfaceDownCmd)

    def upInterfaceForPort(self, int=None):
        sess = self.allspsessions[2]
        if int is None:
            int = self.ipsla_interface
        self.step.genStep('Bring up interface on appliance')
        interfaceUpCmd = 'no interface %s shutdown' % int
        sess.execute(interfaceUpCmd)

    def shutdownInterfaceForPing(self, remote_int=None, tg=None):
        if remote_int is None:
            remote_int = self.remote_device_interface
        if tg is None:
            tg = self.tgs[2]
        self.step.genStep('Shut down interface on %s of TG'% remote_int)
        interfaceDownCmd = 'ifdown ' + remote_int
        self.step.genInfo(interfaceDownCmd)
        tg['tgsess'].execute(interfaceDownCmd)
        time.sleep(10)

    def upInterfaceForPing(self, remote_int=None, tg=None):
        if remote_int is None:
            remote_int = self.remote_device_interface
        if tg is None:
            tg = self.tgs[2]
        self.step.genStep('Bring interface up on %s of TG'% remote_int)
        interfaceUpCmd = 'ifup ' + remote_int
        self.step.genInfo(interfaceUpCmd)
        tg['tgsess'].execute(interfaceUpCmd)
        time.sleep(10)

    def change_int_state(self, monitor_type=None, to_state=None):
        if monitor_type is None:
            monitor_type = self.monitor_type
        if to_state is None:
            to_state = self.int_state
        if monitor_type == 'port-monitor':
            if to_state == "up":
                self.upInterfaceForPort()
            elif to_state == "down":
                self.shutdownInterfaceForPort()
        elif (monitor_type == 'ip-monitor') or (monitor_type == 'http-monitor'):
            if to_state == "up":
                self.upInterfaceForPing()
            elif to_state == "down":
                self.shutdownInterfaceForPing()

    def stophttpservice(self, tg=None):
        if tg is None:
            tg = self.tgs[2]
        self.step.genStep('Shut down HTTP service on TG')
        cmd = 'service httpd stop'
        self.step.genInfo(cmd)
        tg['tgsess'].execute(cmd)

    def starthttpservice(self, tg=None):
        if tg is None:
            tg = self.tgs[2]
        self.step.genStep('Start down HTTP service on TG')
        cmd = 'service httpd start'
        self.step.genInfo(cmd)
        tg['tgsess'].execute(cmd)

    def deleteIPSLARule(self, manager=None, sp=None):
        self.step.genStep('Delete IPSLA rule')
        if manager is None:
            manager = self.ipsla_manager
        if sp is None:
            sp = self.sp
        url = RestURL.IPSLA_CONFIG_MANAGERS + "/" + manager
        applianceRestDeleteBySp(url,sp)

    def deleteIPSLARuleMultiple(self, manager_list=None, sp=None):
        self.step.genStep('Delete Multiple IPSLA rules')
        if manager_list is None:
            manager_list = self.ipsla_manager_list
        if sp is None:
            sp = self.sp
        for manager in manager_list:
            url = RestURL.IPSLA_CONFIG_MANAGERS + "/" + manager
            applianceRestDeleteBySp(url,sp)

    def createThirdpartyTunnel(self, sp=None, tunneldata=None, tunnel_name=None, src=None, dest=None):
        self.step.genStep('create third party tunnel on appliance.')
        if sp is None:
            sp = self.sp
        if tunnel_name is None:
            tunnel_name = self.ipsla_thirdparty_tunnel
        if src is None:
            src = self.tunnel_source
        if dest is None:
            dest = self.tunnel_dest

        if tunneldata is None:
            # tunneldata = {
            #         "ptTunnelUi_10": {
            #             "admin": "up",
            #             "alias": tunnel_name,
            #             "mode": "ipsec_ip",
            #             "source": src,
            #             "destination": dest,
            #             "max_bw_auto": True,
            #             "max_bw": 0,
            #             "nat_mode": "none",
            #             "ipsec_enable": True,
            #             "ipsec_arc_window": "1024",
            #             "ipsec": {
            #                 "security": {
            #                     "ah": {
            #                         "algorithm": "sha1"
            #                     },
            #                     "esp": {
            #                         "algorithm": ""
            #                     }
            #                 },
            #                 "exchange_mode": "main",
            #                 "ike_aalg": "sha1",
            #                 "ike_ealg": "default",
            #                 "dhgroup": "2",
            #                 "pfs": "true",
            #                 "pfsgroup": "2",
            #                 "id_type": "address",
            #                 "ike_version": 1,
            #                 "id_str": "",
            #                 "dpd_delay": 10,
            #                 "dpd_retry": 3,
            #                 "ike_lifetime": 360,
            #                 "lifetime": 360,
            #                 "lifebytes": 0,
            #                 "ike_id_local": "",
            #                 "ike_id_remote": ""
            #             },
            #             "peername": "",
            #             "presharedkey": "<redacted>"
            #         }
            #     }
            tunneldata = {
                    "ptTunnelUi_10": {
                        "admin": "up",
                        "alias": tunnel_name,
                        "mode": "ipsec_ip",
                        "source": src,
                        "destination": dest,
                        "max_bw_auto": True,
                        "max_bw": 0,
                        "nat_mode": "none",
                        "ipsec_enable": True,
                        "ipsec_arc_window": "disable",
                        "ipsec": {
                            "security": {
                                "ah": {
                                    "algorithm": "sha1"
                                },
                                "esp": {
                                    "algorithm": "aes128"
                                }
                            },
                            "exchange_mode": "main",
                            "ike_aalg": "sha1",
                            "ike_ealg": "aes128",
                            "dhgroup": "2",
                            "pfs": True,
                            "pfsgroup": "2",
                            "id_type": "address",
                            "ike_version": 1,
                            "id_str": "",
                            "dpd_delay": 10,
                            "dpd_retry": 3,
                            "ike_lifetime": 360,
                            "lifetime": 360,
                            "lifebytes": 0,
                            "ike_id_local": self.tunnel_source,
                            "ike_id_remote": ""
                        },
                        "peername": "",
                        "presharedkey": lab_credentials.get('ipsec_psk')
                    }
                }
        appliancePostBySp(RestURL.THIRD_PARTY_TUNNELS_CONFIG, tunneldata, sp)

    def DeleteThirdpartyTunnel(self, tunnel_id=None, sp=None):
        if sp is None:
            sp = self.sp
        if tunnel_id is None:
            allids = applianceGetBySp(RestURL.THIRD_PARTY_TUNNELS_ALLIDS, sp)
            for id in allids:
                if "ptTunnel" in id:
                    tunnel_id = id
                    break
        if tunnel_id is not None:
            tail_url = RestURL.THIRD_PARTY_TUNNELS_CONFIG + "/" + tunnel_id
            applianceRestDeleteBySp(tail_url, sp)

    def createVTI(self, sp=None, vtidata=None, tunnel_name=None, vti_ip=None, mask=None, side="wan", zone_id=0, label=""):
        self.step.genStep('Create vti interface on appliance')
        if sp is None:
            sp = self.sp
        if tunnel_name is None:
            tunnel_name = self.ipsla_thirdparty_tunnel
        if vti_ip is None:
            vti_ip = self.vti_ip
        if mask is None:
            mask = self.vti_mask
        if vtidata is None:
            vtidata = {
                self.vti: {
                    "ipaddr": vti_ip,
                    "nmask": mask,
                    "tunnel": tunnel_name,
                    "side":side,
                    "label": label,
                    "zone": zone_id,
                    "gms_marked": "false"
                }
            }
        appliancePostBySp(RestURL.VTI, vtidata, sp)

    def createBGP(self, sp=None, neighbor_ip=None, vti=None, vti_ip=None, remote_as=None, rtr_id=None, bgp_enable_data=None, bgpdata=None):
        self.step.genStep('Create BGP session with third party device over vti')
        if sp is None:
            sp = self.sp
        if neighbor_ip is None:
            neighbor_ip = self.remote_vti_ip
        if vti is None:
            vti = self.vti
        if remote_as is None:
            remote_as = self.remote_as
        if rtr_id is None:
            rtr_id = self.rtr_id
        if bgp_enable_data is None:
            bgp_enable_data = {
                "rtr_id": rtr_id,
                "asn": 100,
                "enable": True,
                "log_nbr_msgs": False,
                "graceful_restart_en": False,
                "max_restart_time": 120,
                "stale_path_time": 150,
                "remote_as_path_advertise": False
            }
        appliancePostBySp(RestURL.BGP_CONFIG, bgp_enable_data, sp)
        if bgpdata is None:
            bgpdata = {
                    neighbor_ip: {
                        "self": neighbor_ip,
                        "lcl_interface": vti,
                        "rtmap_inbound": "default_rtmap_bgp_inbound_br",
                        "rtmap_outbound": "default_rtmap_bgp_outbound_br",
                        "remote_as": remote_as,
                        "password": "",
                        "enable": True,
                        "next_hop_self": False,
                        "ka": 30,
                        "hold": 90,
                        "gms_marked": False
                }
            }
        appliancePostBySp(RestURL.BGP_CONFIG_NEIGHBOR, bgpdata, sp)

    def DeleteVTI(self, vti_name=None, sp=None):
        if sp is None:
            sp = self.sp
        if vti_name is None:
            vti_name = self.vti
        vti_data = applianceGetBySp(RestURL.VTI, sp)
        if vti_data:
            tail_url = RestURL.VTI + "/" + vti_name
            applianceRestDeleteBySp(tail_url, sp)

    def DeleteallBGP(self, sp=None):
        if sp is None:
            sp = self.sp
        bgp_data = applianceGetBySp(RestURL.BGP_CONFIG_NEIGHBOR, sp)
        if bgp_data:
            applianceRestDeleteBySp(RestURL.BGP_CONFIG_NEIGHBOR, sp)

    def checkalarm(self, sp=None, name=None, severity=None, expected_alarm=None):
        self.step.genStep("Check Alarm")
        if sp is None:
            sp = self.sp
        if severity is None:
            severity = "WARNING"
        if name is None:
            name = "IP SLA monitor down"
        if expected_alarm is None:
            expected_alarm = self.expected_alarm
        appliance_id = self.gms_rest.getAppliancesNepk(self.sp['name'])
        alarms_detail = self.gms_rest.getApplianceAlarmById(appliance_id)
        alarm_count = 0
        for alarm in alarms_detail:
            self.step.genInfo(str(alarm))
            if (alarm['name'] == name) and (alarm['severity'] == severity):
                alarm_count += 1
        assert_equal(alarm_count, expected_alarm, "Expected number of alarms not found")

    def check_action(self, expected_action=None, expected_alarm=None, tunnel_state=None, bgp_state=None):
        time.sleep(2)
        if expected_action is None:
            expected_action = self.expected_action
        if expected_action == "alarm":
            self.checkalarm(expected_alarm=expected_alarm)
        elif expected_action == "tunnel":
            self.checktunnelstate(expected=tunnel_state)
        elif expected_action == "passtunnel":
            self.checktunnelstate(expected=tunnel_state, tunnel_type="passthrough")
        elif expected_action == "bgp":
            time.sleep(60) # BGP takes time to change the state
            self.checkbgpstate(expected=bgp_state)

    def createDelayLoss(self, session=None, delay="0", loss="0", interfaces=None):
        # This method will configure delay and loss with kwanem tool on wanem device
        # these steps need to be done manually on wanem before adding delay
        # step1- execute the command:  insmod /tools/lib/kwanem.ko
        # step2 - execute the command : cp /proc/kwanem/config /root/config
        self.step.genStep('Add delay or loss to the wanem interfaces')
        if session is None:
            session = self.wanem_session
        result = session.execute("cat /proc/kwanem/config_adapters")
        if "No such file or directory" in result:
            session.execute("insmod /root/tools/lib/kwanem.ko")
            session.execute("yes | cp /proc/kwanem/config /root/config")
            res = session.execute("cat /proc/kwanem/config_adapters")
            assert_true("Adapter Configuration" in res)
        cmd1 = 'echo -e "'
        if interfaces is None:
            interfaces = self.delayloss_int
        for int in interfaces:
            cmd1 = cmd1 + int + ' 155000 155000 ' + delay + ' ' + loss + '\n'
        cmd1 = cmd1 + '" > /root/config'
        cmd2 = 'cat /root/config > /proc/kwanem/config'
        session.execute(cmd1)
        session.execute(cmd2)

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            #self.deleteIPSLARule()
            self.createDelayLoss(delay="0", loss="0")
            clearAllTgInfos(self.tgs)
            self.step.genStep("Close sessions.")
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def systemVxoaIPSLATemp(self, sp=None, create_tp_tunnel=False, create_vti=False, create_bgp=False, conf_ipsla=True, conf_multiple_ipsla=False, check_ipsla_state=True, change_int_state=True, check_action=True, create_loss=False, create_delay=False, delete_ipsla=True, rebootapp=False):
        if sp is None:
            sp = self.sp
        if create_tp_tunnel:
            self.createThirdpartyTunnel()
            time.sleep(60)
        if create_vti:
            self.createVTI()
        if create_bgp:
            self.createBGP()
        if conf_multiple_ipsla:
            self.configIPSLA(monitor_type="multiple")
        elif conf_ipsla:
            self.configIPSLA()
        if create_delay and create_loss:
            self.createDelayLoss(delay=self.delay, loss=self.loss)
            if conf_multiple_ipsla:
                self.checkIPSLAState(multiple=True, multiple_ipsla_state_expected=self.multiple_ipsla_state_expected)
            else:
                self.checkIPSLAState(expected=self.ipsla_state_expected)
            if check_action:
                self.check_action(expected_alarm=self.expected_alarm, tunnel_state=self.expected_tunnel_state, bgp_state=self.expected_bgp_state)
        elif create_delay:
            self.createDelayLoss(delay=self.delay)
            if conf_multiple_ipsla:
                self.checkIPSLAState(multiple=True, multiple_ipsla_state_expected=self.multiple_ipsla_state_expected)
            else:
                self.checkIPSLAState(expected="Down")
            if check_action:
                self.check_action(expected_alarm=1, tunnel_state="Down", bgp_state="Down")
            self.createDelayLoss(delay="0")
            if conf_multiple_ipsla:
                self.checkIPSLAState(multiple=True, multiple_ipsla_state_expected=self.changed_multiple_ipsla_state_expected)
            else:
                self.checkIPSLAState(expected="Up")
            if check_action:
                self.check_action(expected_alarm=0, tunnel_state="Up", bgp_state="Up")
        elif create_loss:
            self.createDelayLoss(loss=self.loss)
            if conf_multiple_ipsla:
                self.checkIPSLAState(multiple=True, multiple_ipsla_state_expected=self.multiple_ipsla_state_expected)
            else:
                self.checkIPSLAState(expected="Down")
            if check_action:
                self.check_action(expected_alarm=1, tunnel_state="Down", bgp_state="Down")
            self.createDelayLoss(loss="0")
            if conf_multiple_ipsla:
                self.checkIPSLAState(multiple=True, multiple_ipsla_state_expected=self.changed_multiple_ipsla_state_expected)
            else:
                self.checkIPSLAState(expected="Up")
            if check_action:
                self.check_action(expected_alarm=0, tunnel_state="Up", bgp_state="Up")
        if change_int_state:
            self.change_int_state(to_state="down")
            if conf_multiple_ipsla:
                self.checkIPSLAState(multiple=True, multiple_ipsla_state_expected=self.multiple_ipsla_state_expected)
            else:
                self.checkIPSLAState(expected="Down")
            if check_action:
                self.check_action(expected_alarm=1, tunnel_state="Down", bgp_state="Down")
            self.change_int_state(to_state="up")
            if conf_multiple_ipsla:
                self.checkIPSLAState(multiple=True, multiple_ipsla_state_expected=self.changed_multiple_ipsla_state_expected)
            else:
                self.checkIPSLAState(expected="Up")
            if check_action:
                self.check_action(expected_alarm=0, tunnel_state="Up", bgp_state="Up")
        if delete_ipsla:
            if conf_multiple_ipsla:
                self.deleteIPSLARuleMultiple()
            else:
                self.deleteIPSLARule()
        if rebootapp:
            reboot_data = {"reboot_type": "Normal", "save_db": 'true', "clear_nm": 'false', "next_partition": '',
                           "delay": 0, "applyBeforeReboot": {"hostname": ""}}
            self.step.genStep("Reboot appliance")
            appliancePostBySp(RestURL.REBOOT, reboot_data, sp)
            time.sleep(300) # waiting for the appliance to come back after a reboot
            self.allspsessions = []
            for sp in self.sps:
                app_sess = ApplianceSession(sp)
                self.allspsessions.append(app_sess)
                self.spsession[sp['name']] = app_sess
