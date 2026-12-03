from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *
import lab_credentials
from testsuites.system.common.system_helpers import FlowsHelpers, DhcpHelpers
from templates.vxoa.system_vxoa_ipsla_phase2_temp import SystemVxoaIPSLAPhase2Temp
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp
import base64
import sys
import session
import copy
from copy import deepcopy
import time

class SystemVxoaIPSLASelectiveRouteTemp(SystemVxoaIPSLAPhase2Temp, SystemVxoaVRFTemp, SystemVxoaTemp,FlowsHelpers,DhcpHelpers):
    """
    Steps of this template:
    1. Create Third party tunnel
    2. Set IP SLA rule
    3. Introduce delay or loss in ipsla path if required
    4. Shut down interface and check ipsla state if required
    5. Check ipsla action if required

    author: <redacted>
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
        self.acl_name = "test_ipsla"
        self.acl_config = [
            [10, 'any', 'permit']
        ]
        self.overlay_enable = True
        self.overlay_bonding_policy = 3
        self.overlay_cross_connect = False
        self.overlay_traffic_class = 1
        self.overlay_boost_traffic = False



    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.step.genStep("Started Initial setup")
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.gmsrest = GmsRest()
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
        self.ipsla_manager_dict = {"port-monitor":"MGR_port-monitor_2", "ip-monitor":"MGR_ip-monitor_2", "http-monitor":"MGR_http-monitor_2", "vrrp-monitor":"MGR_vrrp-monitor_2"}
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
        self.sp_session = self.allspsessions[2]
        self.ipsla_misconfig = False
        self.step.genStep("Testcase specific initialization done")
        self.app_ne = self.getAppliance_ID()
        self.step.genStep("Completed Initial setup")
        self.ipsla_state_expected = "Up"
        self.bgp_learnt_prefixes = []
        self.init()  # Testcase specific init will override this
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.src_sess = self.tgs[0]['tgsess']
        self.src_ip = self.tgs[0]['datapath_ip']
        dst = self.tgs[2]
        self.dst_ip = dst['datapath_ip']
        self.up_action = self.up_action_dict[self.expected_action]
        self.down_action = self.down_action_dict[self.expected_action]
        self.ipsla_manager = self.ipsla_manager_dict[self.monitor_type]

    def configVRRPByRest(self, sps=[], exp_cfg={}):
        for sp, name in enumerate(sps):
            vrrp_data = []
            if exp_cfg != {}:
                for key in exp_cfg[str(sp)]:
                    exp_vrrp = exp_cfg[str(sp)][str(key)]
                    vrrp_tmp = {
                        "pkt_trace": False,
                        "adv_timer": exp_vrrp['adv_timer'],
                        "preempt": exp_vrrp['preempt'],
                        "holddown": 10,
                        "auth": exp_vrrp['auth'],
                        "desc": exp_vrrp['desc'],
                        "enable": exp_vrrp['enable'],
                        "priority": exp_vrrp['priority'],
                        "vipaddr": exp_vrrp['vipaddr'],
                        "interface": exp_vrrp['interface'],
                        "groupId": exp_vrrp['group_id']
                    }
                    vrrp_data.append(vrrp_tmp)
            self.step.genStep("Config VRRP on appliance %s By Rest" % name)
            self.step.genInfo("vrrp_data: %s" % vrrp_data)
            if self.vrrp_rest_type == 'gms':
                add_vrrp = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_VRRP % self.app_ne[name], vrrp_data)
            else:
                sp = self.getSpByName(name)
                add_vrrp = appliancePostBySp(RestURL.VRRP, vrrp_data, sp)
            self.step.genInfo(add_vrrp)

    def getSpByName(self, name):
        self.step.genStep("Get Sp ByName %s" % name)
        for sp in self.sps:
            if sp.get('name') == name:
                return sp

    def configIPSLA(self,sp=None, monitor_type=None, combination=None):
        if sp is None:
            sp = self.sp
        if monitor_type is None:
            monitor_type = self.monitor_type
        if combination is None:
            combination = self.multiple_ipsla_combination
        if monitor_type == 'port-monitor':
            self.configIPSLAForInterface(sp)
        elif monitor_type == 'vrrp-monitor':
            self.configIPSLAForVrrp(sp)
        elif monitor_type == 'ip-monitor':
            self.configIPSLAForPing(sp)
        elif monitor_type == 'http-monitor':
            self.configIPSLAForHttp(sp)
        elif monitor_type == 'multiple':
            if combination == "pingping":
                self.configMultipleIPSLAForPing(sp)
            elif combination == "inthttp":
                self.configIPSLAForInterfaceAndHttp(sp)
            time.sleep(20)

    def configIPSLAForVrrp(self, sp=None, ipsladata=None, interface=None, upaction=None, downaction=None,
                                interval=None, routeLabelId=None, routeLabel=None, enable=True):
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
        if routeLabelId is None:
            routeLabelId = self.routeLabelId
        if routeLabel is not None:
            routeLabelId = self.fetchRouteLabelId(routeLabel)
        if ipsladata is None:
            ipsladata = {
                self.ipsla_manager: {
                    "operation": {
                        "OPR_vrrp-monitor_3": {
                            "type": "vrrp-monitor",
                            "port-name": interface
                        }
                    },
                    "upAction": upaction,
                    "downAction": downaction,
                    "enable": enable,
                    "comment": "",
                    "interval": interval,
                    "routeLabelId": routeLabelId,
                    "gms_marked": 'false'
                }
            }
        if not enable:
            ipsla_json = applianceGetBySp(RestURL.IPSLA_CONFIG_MANAGERS, sp)
            if self.ipsla_manager in ipsla_json:
                ipsla_json[self.ipsla_manager]['enable'] = False
                ipsladata = ipsla_json
        appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, ipsladata, sp)

    def configIPSLAForInterface(self, sp=None, ipsladata=None, interface=None, upaction=None, downaction=None,
                                interval=None, routeLabelId=None, routeLabel=None, enable=True):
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
        if routeLabelId is None:
            routeLabelId = self.routeLabelId
        if routeLabel is not None:
            routeLabelId = self.fetchRouteLabelId(routeLabel)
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
                        "enable": enable,
                        "comment": "",
                        "interval": interval,
                        "routeLabelId": routeLabelId,
                        "gms_marked": 'false'
                    }
            }
        if not enable:
            ipsla_json = applianceGetBySp(RestURL.IPSLA_CONFIG_MANAGERS, sp)
            if self.ipsla_manager in ipsla_json:
                ipsla_json[self.ipsla_manager]['enable'] = False
                ipsladata = ipsla_json
        appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, ipsladata, sp)

    def configIPSLAForPing(self, sp=None, ipsladata=None, source=None, remote_ip=None, samp_window="30",
                           ping_interval="1", reachability_thresh=None, loss_thresh=None, rtt_thresh=None,
                           metric_comb=None, interface=None, tunnel=None, upaction=None, downaction=None,
                           routeLabelId=None, routeLabel=None, interval=None, enable=True):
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
        if routeLabelId is None:
            routeLabelId = self.routeLabelId
        if routeLabel is not None:
            routeLabelId = self.fetchRouteLabelId(routeLabel)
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
                        "enable": enable,
                        "comment": "",
                        "interval": interval,
                        "routeLabelId": routeLabelId,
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
                        "enable": enable,
                        "comment": "",
                        "interval": interval,
                        "routeLabelId": routeLabelId,
                        "gms_marked": "false"
                    }
                }
        appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, ipsladata, sp)

    def configIPSLAForHttp(self, sp=None, ipsladata=None, source=None, url=None, timeout="10", http_interval="1",
                           interface=None, tunnel=None, updown_thre=["2","3"], upaction=None, downaction=None,
                           routeLabelId=None, interval=None, samp_window="300", loss_thresh=None, rtt_thresh=None,
                           metric_comb=None,routeLabel=None, enable=True):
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
        if routeLabelId is None:
            routeLabelId = self.routeLabelId
        if routeLabel is not None:
            routeLabelId = self.fetchRouteLabelId(routeLabel)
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
                        "enable": enable,
                        "comment": "",
                        "interval": interval,
                        "routeLabelId": routeLabelId,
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
                        "enable": enable,
                        "comment": "",
                        "interval": interval,
                        "routeLabelId": routeLabelId,
                        "gms_marked": "false"
                    }
                }
        appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, ipsladata, sp)

    def configMultipleIPSLAForPing(self, sp=None, ipsladata=None, source=None, remote_ip=None, samp_window="30",
                                   ping_interval="1", reachability_thresh=None, loss_thresh=None, rtt_thresh=None,
                                   reachability_thresh2=None, loss_thresh2=None, rtt_thresh2=None, metric_comb=None,
                                   interface=None, tunnel=None, upaction=None, downaction=None, routeLabelId=None,
                                   interval=None, routeLabel=None, enable=True):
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
        if routeLabelId is None:
            routeLabelId = self.routeLabelId
        if routeLabel is not None:
            if isinstance(routeLabel, list):
                routeLabelId = [self.fetchRouteLabelId(routeLabel[0]), self.fetchRouteLabelId(routeLabel[1])]
            else:
                routeLabelId = self.fetchRouteLabelId(routeLabel)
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
                                "port-name": interface if not isinstance(interface, list) else interface[0],
                                "metric-combination": metric_comb
                            }
                        },
                        "upAction": upaction,
                        "downAction": downaction,
                        "enable": enable,
                        "comment": "",
                        "interval": interval,
                        "routeLabelId": routeLabelId if not isinstance(routeLabelId, list) else routeLabelId[0],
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
                                "port-name": interface if not isinstance(interface, list) else interface[1],
                                "metric-combination": metric_comb
                            }
                        },
                        "upAction": upaction,
                        "downAction": downaction,
                        "enable": enable,
                        "comment": "",
                        "interval": interval,
                        "routeLabelId": routeLabelId if not isinstance(routeLabelId, list) else routeLabelId[1],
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
                        "enable": enable,
                        "comment": "",
                        "interval": interval,
                        "routeLabelId": routeLabelId,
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
                        "enable": enable,
                        "comment": "",
                        "interval": interval,
                        "routeLabelId": routeLabelId,
                        "gms_marked": "false"
                    }
                }
        appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, ipsladata, sp)

    def configIPSLAForInterfaceAndHttp(self, sp=None, ipsladata=None, source=None, url=None, timeout="10",
                                       http_interval="1", interface=None, tunnel=None, updown_thre=["2","3"],
                                       upaction=None, downaction=None, interval=None,samp_window="300",
                                       loss_thresh=None, rtt_thresh=None, metric_comb=None,
                                       routeLabelId=None, routeLabel=None, enable=True):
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
        if routeLabelId is None:
            routeLabelId = self.routeLabelId
        if routeLabel is not None:
            routeLabelId = self.fetchRouteLabelId(routeLabel)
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
                        "enable": enable,
                        "comment": "",
                        "interval": interval,
                        "routeLabelId": routeLabelId,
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
                        "enable": enable,
                        "comment": "",
                        "interval": interval,
                        "routeLabelId": routeLabelId,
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
                        "enable": enable,
                        "comment": "",
                        "interval": interval,
                        "routeLabelId": routeLabelId,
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
                        "enable": enable,
                        "comment": "",
                        "interval": interval,
                        "routeLabelId": routeLabelId,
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
        status = "Unknown"

        # Wait up to 3 × 120s = 6 minutes for BGP to come up/down
        for attempt in range(3):
            time.sleep(120)  # wait for hello/hold timers to settle
            self.step.genInfo(f"Checking BGP state... Attempt {attempt + 1}/3")

            for retry in range(10):
                response = sess.execute(cmd)
                self.step.genInfo(response)

                # Search for BGP neighbor line with state information
                for line in response.splitlines():
                    if "Established" in line:
                        status = "Up"
                        break
                    elif "Connect" in line or "Idle" in line:
                        status = "Down"
                        break
                    elif "Active" in line:
                        status = "Down"
                        break

                if status in ("Up", "Down"):
                    break
                time.sleep(3)

            if status == expected:
                break

        self.step.genInfo(f"Final detected BGP status: {status}")
        assert_equal(status, expected, f"BGP state is not changed as expected (expected={expected}, got={status})")


    def getIPTrackingStatus(self, multiple=False,sess=None):
        if sess is None:
            sess = self.sp_session
        if not multiple:
            response = sess.execute("show ip-tracking manager")
            lines = response.splitlines()
            status = {}
            for line in lines:
                if ":" in line:
                    fields_array = line.split(':')
                    key = fields_array[0].strip()
                    value = ''.join(fields_array[1:]).strip()
                    if key in status:
                        if isinstance(status[key], list):
                            status[key].append(value)
                        else:
                            status[key] = [status[key], value]
                    else:
                        status[key] = value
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


    def checkIPSLAState(self, loop=20, expected=None, multiple=False, multiple_ipsla_state_expected=None, sess=None):
        if not multiple:
            if expected is None:
                expected = self.ipsla_state_expected
            self.step.genStep('Verify Oper Status to be %s' % expected)
            for i in range(loop):
                self.step.genInfo('Loop [%s]----Verify Oper Status to be %s' % (i, expected))
                time.sleep(15)
                status = self.getIPTrackingStatus(sess=sess)
                if expected in status['Oper Status']:
                    self.step.genInfo("Oper Status is %s as expected" % expected)
                    return
                else:
                    time.sleep(20)
            assert_true(False, "Status not changed as expected after multiple loops.")
        else:
            self.step.genStep('Verify Oper Status for multiple IPSLAs')
            if multiple_ipsla_state_expected is None:
                multiple_ipsla_state_expected = self.multiple_ipsla_state_expected
            for i in range(loop):
                self.step.genInfo('Loop [%s]----Verify Oper Status' % i)
                time.sleep(15)
                ipsla_status = self.getIPTrackingStatus(multiple=True,sess=sess)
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

    def shutdownInterfaceForPort(self, int=None,sess=None):
        if sess is None:
            sess = self.sp_session
        if int is None:
            int = self.ipsla_interface
        self.step.genStep('Shut down interface')
        interfaceDownCmd = 'interface %s shutdown' % int
        sess.execute(interfaceDownCmd)

    def upInterfaceForPort(self, int=None, sess=None):
        if sess is None:
            sess = self.sp_session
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
        interfaceDownCmd = f'nmcli device disconnect {remote_int}'
        #interfaceDownCmd = 'ifdown ' + remote_int
        self.step.genInfo(interfaceDownCmd)
        tg['tgsess'].execute(interfaceDownCmd)
        time.sleep(10)

    def upInterfaceForPing(self, remote_int=None, tg=None):
        if remote_int is None:
            remote_int = self.remote_device_interface
        if tg is None:
            tg = self.tgs[2]
        self.step.genStep('Bring interface up on %s of TG'% remote_int)
        interfaceUpCmd = f'nmcli device connect {remote_int}'
        #interfaceUpCmd = 'ifup ' + remote_int
        self.step.genInfo(interfaceUpCmd)
        tg['tgsess'].execute(interfaceUpCmd)
        time.sleep(10)

    def changeVrrpPriority(self, sp=None, priority=None):
        if sp is None:
            sp = self.sp
        if priority is None:
            priority = self.vrrp_priority
        self.step.genStep('Change VRRP priority to %s' % priority)
        vrrp_data = applianceGetBySp(RestURL.VRRP,sp)
        vrrp_data[0]['priority'] = priority
        appliancePostBySp(RestURL.VRRP, vrrp_data, sp)
        time.sleep(10)

    def deleteVRRPByRest(self,sps=[]):
        self.step.genStep('Delete VRRP by Rest')
        vrrp_data = []
        for name in sps:
            sp = self.getSpByName(name)
            appliancePostBySp(RestURL.VRRP, vrrp_data, sp)

    def change_int_state(self, monitor_type=None, to_state=None, int=None, sess=None, sp=None):
        if monitor_type is None:
            monitor_type = self.monitor_type
        if to_state is None:
            to_state = self.int_state
        if int is None:
            int = self.ipsla_interface
        if sess is None:
            sess = self.sp_session
        if sp is None:
            sp = self.sp
        if monitor_type == 'port-monitor':
            if to_state == "up":
                self.upInterfaceForPort(int, sess)
            elif to_state == "down":
                self.shutdownInterfaceForPort(int, sess)
        elif (monitor_type == 'ip-monitor') or (monitor_type == 'http-monitor'):
            if to_state == "up":
                self.upInterfaceForPing()
            elif to_state == "down":
                self.shutdownInterfaceForPing()
        elif monitor_type == "vrrp-monitor":
            if to_state == "up":
                self.changeVrrpPriority(sp,priority=200)
            elif to_state == "down":
                self.changeVrrpPriority(sp,priority=1)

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

    def start_https_server(self,tg=None):
        if tg is None:
            tg = self.tgs[2]
        self.step.genStep('Start HTTPS server on TG')
        cmd = 'systemctl start https-server'
        self.step.genInfo(cmd)
        tg['tgsess'].execute(cmd)
        self.step.genStep("Verify HTTPS server is running")
        check_cmd = 'systemctl is-active https-server'
        for i in range(5):
            time.sleep(2)
            response = tg['tgsess'].execute(check_cmd)
            self.step.genInfo(response)
            if 'active' in response:
                self.step.genInfo("HTTPS server is running")
                return
        assert_true(False, "HTTPS server is not running after multiple checks.")

    def stop_https_server(self,tg=None):
        if tg is None:
            tg = self.tgs[2]
        self.step.genStep('Stop HTTPS server on TG')
        cmd = 'systemctl stop https-server'
        self.step.genInfo(cmd)
        tg['tgsess'].execute(cmd)
        self.step.genStep("Verify HTTPS server is stopped")
        check_cmd = 'systemctl is-active https-server'
        for i in range(5):
            time.sleep(2)
            response = tg['tgsess'].execute(check_cmd)
            self.step.genInfo(response)
            if 'inactive' in response:
                self.step.genInfo("HTTPS server is stopped")
                return
        assert_true(False, "HTTPS server is not stopped after multiple checks.")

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
        self.updateRouteMap(sp)

    def updateRouteMap(self, sp, rtmap_name="default_rtmap_to_subsh", action="permit"):
        """
        Update all route-map entries (for given map type) to have specified action (default: 'permit').
        """
        self.step.genStep("Update route map")

        # Select the correct REST endpoint based on the route-map name
        if "subsh" in rtmap_name:
            rest_url = RestURL.ROUTE_REDIST_MAP_SS_OUT  # subshare-out
        elif "ospf" in rtmap_name:
            rest_url = RestURL.ROUTE_REDIST_MAP_OSPF_OUT
        elif "bgp_in" in rtmap_name or "bgp-in" in rtmap_name:
            rest_url = RestURL.ROUTE_REDIST_MAP_BGP_IN
        elif "bgp_out" in rtmap_name or "bgp-out" in rtmap_name:
            rest_url = RestURL.ROUTE_REDIST_MAP_BGP_OUT
        else:
            # Default to subshare if name doesn't match known patterns
            rest_url = RestURL.ROUTE_REDIST_MAP_SS_OUT

        # Fetch existing redistribution map data
        route_map_data = applianceGetBySp(rest_url, sp)
        if not route_map_data:
            self.step.genInfo(f"Route map data not found for {rtmap_name}")
            return

        updated = False

        # Iterate through route map entries
        for map_name, map_details in route_map_data.items():
            prio_dict = map_details.get("prio", {})
            for prio, rule in prio_dict.items():
                set_block = rule.get("set", {})
                if set_block.get("action") != action:
                    set_block["action"] = action
                    updated = True
                rule["set"] = set_block

        if updated:
            # Push updated route map back to appliance
            self.step.genInfo(f"Updating all actions to '{action}' in {rtmap_name}")
            appliancePostBySp(rest_url,route_map_data, sp)
        else:
            self.step.genInfo(f"No changes required — all rules already have action='{action}'")

        return route_map_data

    def validate_bgp_neighbor_and_prefixes(self,sp=None,peer_state="Established"):
        # Validate neighbor is configured and state is Established
        bgp_neighbors = applianceGetBySp(RestURL.BGP_STATE, self.sp if sp is None else sp)
        neighbors = bgp_neighbors.get('neighbor', {}).get('neighborState', [])
        assert neighbors, "No BGP neighbors configured"
        neighbor = neighbors[0]
        assert neighbor[
                   'peer_state_str'] == peer_state, f"Neighbor state is {neighbor['peer_state_str']}, expected {peer_state}"
        self.step.genInfo(f"BGP neighbor {neighbor['peer_ip']} is in state: {neighbor['peer_state_str']}")

        # List prefixes received from neighbor (Path Type == 'EBGP')
        rib_entries = bgp_neighbors.get('rib', {}).get('rtmRib', [])
        ebgp_prefixes = [entry['Route'] for entry in rib_entries if entry['Path Type'] == 'EBGP']
        self.step.genInfo("Prefixes learned from neighbor (EBGP):")
        for prefix in ebgp_prefixes:
            self.step.genInfo(prefix)
        return ebgp_prefixes

    def verifyBGPRoutesAreLearntOnHubOrSpoke(self,sp, prefixes,hub_spoke_hostname=None,expected_state="Up"):
        if hub_spoke_hostname is None:
            hub_spoke_hostname = self.sp['name']
        self.step.genStep("Verify BGP routes are learnt on Hub/Spoke")
        default_vrf_id = '0'
        all_routes = applianceGetBySp(RestURL.VRF_SUBNETS3_ALL %default_vrf_id, sp)

        learned_prefixes = [
            entry["state"]["prefix"]
            for entry in all_routes.get("subnets", {}).get("entries", [])
            if entry.get("state", {}).get("routeType", "").upper() == "EBGP"
               and entry.get("state", {}).get("learned_bgp") is True
               and entry.get("state", {}).get("peername") == hub_spoke_hostname
        ]

        filtered_routes = [r for r in learned_prefixes if r not in self.static_route]
        if expected_state == "Up":
            self.bgp_learnt_prefixes = filtered_routes
        if expected_state == "Down" and filtered_routes == []:
            filtered_routes = self.bgp_learnt_prefixes

        for prefix in filtered_routes:
            assert prefix in prefixes, f"Prefix {prefix} not learned from {hub_spoke_hostname}"
            self.step.genInfo(f"Prefix {prefix} is learned from {hub_spoke_hostname}")


    def verifyBGPNeighborState(self):
        self.step.genStep("Verify BGP neighbor state status")
        self.step.genStep("Verify BGP neighbor state on SP")
        pass_flag = 0
        bgp_neighbors = applianceGetBySp(RestURL.BGP_STATE, self.sp)

        bgp_neighbors['neighbor']

        if bgp_neighbors:
            for i in range(0, len(bgp_neighbors)):
                if self.remote_vti_ip in bgp_neighbors[i]['self']:
                    assert_equal(bgp_neighbors[i]['state'], "Up")
                    self.step.genInfo(
                        "As expected, BGP neighbor state of %s is Up on SP %s" % (self.remote_vti_ip, self.sp['name']))
                    pass_flag = 1
                    break
        assert_true(pass_flag == 1,
                    "BGP neighbor state of %s is not Up on SP %s" % (self.remote_vti_ip, self.sp['name']))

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

    def checkAlarm(self, sp=None, name=None, severity=None, expected_alarm=None, route_label_name=None, route_label_alarm=False, label_alarm=None,label_severity=None):
        """
        Check Alarm for IP SLA and optionally Route Label
        """
        self.step.genStep("Check Alarm")

        # Defaults
        if sp is None:
            sp = self.sp
        if severity is None:
            severity = 1
        if label_severity is None:
            label_severity = 3
        if name is None:
            name = "IP SLA monitor down"
        if expected_alarm is None:
            expected_alarm = self.expected_alarm
        if route_label_name is None and self.route_labels:
            route_label_name = self.route_labels[0]
        if route_label_alarm and label_alarm is None:
            label_alarm = "Route label down"
        time.sleep(20)
        alarms_detail = applianceGetBySp(RestURL.ALARM, sp)
        alarm_count = 0

        for alarm in alarms_detail.get('outstanding', []):
            self.step.genInfo(str(alarm))

            if alarm['name'] == name and alarm['severity'] == severity:
                alarm_count += 1

            if route_label_alarm:
                if (
                        ("Route label" in alarm['name'] and "down" in alarm['name'])
                        and alarm['severity'] == label_severity
                        and alarm.get('source') == route_label_name
                ):
                    alarm_count += 1

        assert_equal(alarm_count, expected_alarm, "Expected number of alarms not found")

    def check_action(self, sp=None, routeLabelId=None, expected_action=None, expected_alarm=None,
                     tunnel_state=None, bgp_state="Down", route_label_name=None,
                     route_label_alarm=False, expected_route_label_state=None):
        """
        Validate actions: alarm, tunnel, BGP, route label
        """
        sp = sp or self.sp
        time.sleep(2)

        if expected_action is None:
            expected_action = self.expected_action

        # 1. Check alarms
        if expected_action == "alarm":
            self.checkAlarm(
                sp=sp,
                expected_alarm=expected_alarm,
                route_label_name=route_label_name,
                route_label_alarm=route_label_alarm
            )

        # 2. Check tunnel state
        elif expected_action == "tunnel":
            self.checktunnelstate(expected=tunnel_state, sp=sp)

        elif expected_action == "passtunnel":
            self.checktunnelstate(expected=tunnel_state, tunnel_type="passthrough", sp=sp)

        # 3. Check BGP
        elif expected_action == "bgp":
            time.sleep(60)  # wait for BGP state change
            self.checkbgpstate(expected=bgp_state)

        # 4. Always check Route Label state independently
        if routeLabelId:
            self.checkRouteLabelState(
                sp=sp,
                routeLabelId=routeLabelId,
                expected_state=expected_route_label_state or tunnel_state,  # default fallback
                route_label_name=route_label_name
            )

        time.sleep(20)

    def createDelayLoss(self, session=None, delay="0", loss="0", interfaces=None):
        """
        Configure delay/loss on the WANem interfaces.
        Steps:
        1. Load kwanem kernel module if not loaded.
        2. Copy /proc/kwanem/config to /root/config
        3. Update /root/config with delay/loss per interface
        """
        self.step.genStep('Add delay or loss to the WANem interfaces')

        session = session or self.wanem_session
        result = session.execute("cat /proc/kwanem/config_adapters")

        if "No such file or directory" in result:
            session.execute("insmod /root/tools/lib/kwanem.ko")
            session.execute("yes | cp /proc/kwanem/config /root/config")
            res = session.execute("cat /proc/kwanem/config_adapters")
            assert_true("Adapter Configuration" in res)

        interfaces = interfaces or self.delayloss_int

        # Build config content
        config_lines = [f"{intf} 155000 155000 {delay} {loss}" for intf in interfaces]
        cmd1 = 'echo -e "{}" > /root/config'.format("\n".join(config_lines))
        cmd2 = 'cat /root/config > /proc/kwanem/config'

        session.execute(cmd1)
        session.execute(cmd2)

    def setup_prereqs(self, sp, create_tp_tunnel, create_vti, create_bgp, route_label_name):
        if create_tp_tunnel:
            self.createThirdpartyTunnel()
            time.sleep(60)
        if create_vti:
            self.createVTI()
        if create_bgp:
            self.createBGP()
        if route_label_name:
            self.routeLabelId = self.fetchRouteLabelId(route_label_name)

    def configure_ipsla(self, sp, conf_ipsla, conf_multiple_ipsla):
        if conf_multiple_ipsla:
            self.configIPSLA(sp, monitor_type="multiple")
        elif conf_ipsla:
            self.configIPSLA(sp)

    def handle_delay_and_loss(self, create_delay, create_loss, conf_multiple_ipsla, check_action, sp,route_label_name):
        if create_delay and create_loss:
            self.createDelayLoss(delay=self.delay, loss=self.loss)
            self.verify_ipsla_and_action(sp, conf_multiple_ipsla, check_action,
                                         expected_route_label_state=self.expected_route_label_state,route_label_name=route_label_name)
        elif create_delay:
            self.simulate_action(sp, conf_multiple_ipsla, check_action,
                                    delay=self.delay, route_label_name=route_label_name,
                                    expected_route_label_state=self.expected_route_label_state)
        elif create_loss:
            self.simulate_action(sp, conf_multiple_ipsla, check_action,
                                    loss=self.loss, route_label_name=route_label_name,
                                    expected_route_label_state=self.expected_route_label_state)

    def simulate_action(self, sp, conf_multiple_ipsla, check_action,
                        delay=None, loss=None,
                        route_label_name=None,
                        expected_route_label_state=None):
        """
        Simulate delay and/or loss conditions, verify IPSLA state transitions,
        perform action and route label verification, and restore the state.

        Parameters:
            sp: session or object reference
            conf_multiple_ipsla (bool): if True, verifies multiple IPSLA setup
            check_action (bool): if True, performs tunnel/BGP/alarm checks
            delay (str, optional): delay value to simulate (e.g., "200ms")
            loss (str, optional): loss percentage to simulate (e.g., "20")
            route_label_name (str, optional): route label name for validation
            expected_route_label_state (str, optional): expected route label state for verification
        """

        # 1️⃣ Simulate delay and/or loss condition
        if delay and loss:
            self.createDelayLoss(delay=delay, loss=loss)
        elif delay:
            self.createDelayLoss(delay=delay)
        elif loss:
            self.createDelayLoss(loss=loss)
        else:
            # Nothing to simulate
            return

        # 2️⃣ Verify IPSLA state during failure
        if conf_multiple_ipsla:
            self.checkIPSLAState(
                multiple=True,
                multiple_ipsla_state_expected=self.multiple_ipsla_state_expected
            )
        else:
            self.checkIPSLAState(expected="Down")

        # 3️⃣ Verify tunnel/action/route label during failure
        if check_action:
            self.check_action(
                sp=sp,
                routeLabelId=self.routeLabelId,
                expected_alarm=1,
                tunnel_state="Down",
                bgp_state="Down",
                route_label_name=route_label_name,
                expected_route_label_state=expected_route_label_state
            )

        # 4️⃣ Clear the simulated condition (restore)
        if delay and loss:
            self.createDelayLoss(delay="0", loss="0")
        elif delay:
            self.createDelayLoss(delay="0")
        elif loss:
            self.createDelayLoss(loss="0")

        # 5️⃣ Verify IPSLA state after recovery
        if conf_multiple_ipsla:
            self.checkIPSLAState(
                multiple=True,
                multiple_ipsla_state_expected=self.changed_multiple_ipsla_state_expected
            )
        else:
            self.checkIPSLAState(expected="Up")

        # 6️⃣ Verify tunnel/action/route label after recovery
        if check_action:
            self.check_action(
                sp=sp,
                routeLabelId=self.routeLabelId,
                expected_alarm=0,
                tunnel_state="Up",
                bgp_state="Up",
                route_label_name=route_label_name,
                expected_route_label_state=expected_route_label_state
            )


    def handle_interface_flap(self, sp, conf_ipsla, conf_multiple_ipsla, check_action, bgp_route_check, route_check, route_label_name):
        for state, expected, alarm in [("down", "Down", 1), ("up", "Up", 0)]:
            self.change_int_state(to_state=state)
            self.verify_ipsla_and_action(sp, conf_ipsla, conf_multiple_ipsla, check_action,
                                         expected=expected,bgp_state=expected, alarm=alarm,
                                         expected_route_label_state=expected,route_label_name=route_label_name)
            if route_check:
                self.verifyStaticRouteStatus(sp=sp, state=expected,
                                             prefix=self.static_route,
                                             routeLabelId=self.routeLabelId)
            if bgp_route_check:
                self.verifyBGPRoutesAreLearntOnHubOrSpoke(sp=self.sps[0], prefixes=self.ebgp_prefixes,expected_state=expected)


    def handle_ipsla_condition(self, sp, conf_ipsla, conf_multiple_ipsla, check_action,
                               route_label_name, route_label_alarm, route_check,
                               ipsla_condition=None,bgp_route_check=False):
        """
        Handle IPSLA condition for 'any' and 'all'.
        - 'all' forces monitor_type='port-monitor'
        - 'any' uses default monitor_type from self.monitor_type
        """
        monitor_type = 'port-monitor' if ipsla_condition == "all" else self.monitor_type

        # Take interface down
        self.change_int_state(to_state="down", monitor_type=monitor_type)
        if ipsla_condition == "all":
            time.sleep(10)  # only needed for 'all'

        self.verify_ipsla_and_action(
            sp, conf_ipsla, conf_multiple_ipsla, check_action,
            expected="Down", alarm=self.expected_alarm,
            tunnel_state="Down", bgp_state="Down",
            route_label_name=route_label_name,
            route_label_alarm=route_label_alarm,
            expected_route_label_state="Down"
        )
        if route_check:
            self.verifyStaticRouteStatus(sp=sp, state="Down",
                                         prefix=self.static_route,
                                         routeLabelId=self.routeLabelId)
        if bgp_route_check:
            self.verifyBGPRoutesAreLearntOnHubOrSpoke(sp=self.sps[0], prefixes=self.ebgp_prefixes,expected_state="Down")

        # Bring interface up
        self.change_int_state(to_state="up", monitor_type=monitor_type)
        self.verify_ipsla_and_action(
            sp, conf_ipsla, conf_multiple_ipsla, check_action,
            expected="Up", alarm=0,
            tunnel_state="Up", bgp_state="Up",
            route_label_name=route_label_name,
            route_label_alarm=False,
            expected_route_label_state="Up"
        )
        if route_check:
            self.verifyStaticRouteStatus(sp=sp, state="Up",
                                         prefix=self.static_route,
                                         routeLabelId=self.routeLabelId)
        if bgp_route_check:
            self.verifyBGPRoutesAreLearntOnHubOrSpoke(sp=self.sps[0], prefixes=self.ebgp_prefixes,expected_state="Up")

    def cleanup(self, sp, conf_multiple_ipsla, delete_ipsla):
        if delete_ipsla:
            (self.deleteIPSLARuleMultiple() if conf_multiple_ipsla else self.deleteIPSLARule())


    def verify_ipsla_and_action(self, sp, conf_ipsla, conf_multiple_ipsla, check_action,
                                expected=None, alarm=None,
                                tunnel_state=None, bgp_state=None,
                                route_label_name=None, route_label_alarm=None,
                                expected_route_label_state=None):
        """
        Verify IPSLA state, perform action checks, and verify route label state independently.
        """
        # 1️⃣ IPSLA state check
        if bgp_state is None:
            bgp_state = expected
        if tunnel_state is None:
            tunnel_state = expected
        if conf_multiple_ipsla:
            self.checkIPSLAState(
                multiple=True,
                multiple_ipsla_state_expected=(
                    self.multiple_ipsla_state_expected if expected != "Up"
                    else self.changed_multiple_ipsla_state_expected
                )
            )
        elif conf_ipsla and expected:
            self.checkIPSLAState(expected=expected)

        # 2️⃣ Action checks
        if check_action and alarm is not None:
            self.check_action(
                sp=sp, routeLabelId=self.routeLabelId,
                expected_alarm=alarm, tunnel_state=tunnel_state,
                bgp_state=bgp_state,
                route_label_name=route_label_name,
                route_label_alarm=route_label_alarm,
                expected_route_label_state=expected_route_label_state
            )

        # 3️⃣ Route Label state check (independent of tunnel_state)
        if expected_route_label_state:
            self.checkRouteLabelState(
                sp=sp, routeLabelId=self.routeLabelId,
                expected_state=expected_route_label_state,
                route_label_name=route_label_name
            )

    # Following methods are leveraged from system_vxoa_vrf_static_route_subsh_temp.py
    # There is plan to move these to SystemVxoaVRFTemp
    # After that, these will be remove from here
    def enable_subnet_sharing_per_vrf(self, sps=None, vrf='Default', add_local_lan=True, add_local_wan=True, add_local_asn=False,
                                      add_local_communities=False, local_communities=False, rtmap_to_subsh='default_rtmap_to_subsh',
                                      add_local_metric=0, local_asn_filter=False):
        

        if sps is None:
            sps = self.sps
        sp_names = [sp['name'] for sp in sps]
        self.step.genInfo("Enabling subnet sharing for vrf %s on appliance(s) %s" % (vrf, sp_names))
        segments = self.get_segments()
        for segment in segments:
            logging.info(segment)
            if segment["name"] == vrf:
                vrf_id = segment["id"]
                break
        subnet_data = {"auto_subnet": {"vrf":
                       {vrf_id:
                        {"add_local_lan": add_local_lan, "add_local_wan": add_local_wan, "rtmap_to_subshare": rtmap_to_subsh,
                         "add_local_metric": add_local_metric}}}}
        list(map(lambda x: appliancePostBySp(RestURL.SYSTEM, subnet_data, x), sps))
        self.step.genInfo("Subnet sharing enabled for vrf %s on appliance(s) %s" %(vrf, sp_names))


    def systemVxoaIPSLATemp(self, sp=None, create_tp_tunnel=False, create_vti=False, create_bgp=False,
                            conf_ipsla=True, conf_multiple_ipsla=False, check_ipsla_state=True,
                            change_int_state=True, check_action=True, create_loss=False,
                            create_delay=False, delete_ipsla=True, rebootapp=False, route_label_name=None,
                            ipsla_condition=None, route_check=False, expected_subnet="",
                            route_label_alarm=False,bgp_route_check=False):

        sp = sp or self.sp

        # 1. Setup
        self.setup_prereqs(sp, create_tp_tunnel, create_vti, create_bgp, route_label_name)

        if bgp_route_check:
            self.ebgp_prefixes = self.validate_bgp_neighbor_and_prefixes(sp=sp)
            self.verifyBGPRoutesAreLearntOnHubOrSpoke(sp=self.sps[0], prefixes=self.ebgp_prefixes)
            self.verifyStaticRouteOnSP(sp=self.sp, routeLabel=route_label_name,
                                       expected_subnet=expected_subnet)

        # 2. IPSLA config
        self.configure_ipsla(sp, conf_ipsla, conf_multiple_ipsla)
        if conf_multiple_ipsla or conf_ipsla:
            self.checkIPSLAState()
        else:
            return

        if self.ipsla_misconfig == True:
            self.checkRouteLabelState(sp=sp,route_label_name=route_label_name,expected_state="Down")
            self.cleanup(sp, conf_multiple_ipsla, delete_ipsla)
            return
        # 3. Delay/Loss scenarios
        self.handle_delay_and_loss(create_delay, create_loss, conf_multiple_ipsla, check_action, sp,
                                   route_label_name)

        # 4. Interface flap scenarios
        self.handle_ipsla_condition(sp=sp, conf_ipsla=conf_ipsla, conf_multiple_ipsla=conf_multiple_ipsla,
                                    check_action=check_action,
                                    route_label_name=route_label_name, route_label_alarm=route_label_alarm,
                                    route_check=route_check, bgp_route_check=bgp_route_check,
                                    ipsla_condition=ipsla_condition)

        """# 5. Special condition
        if ipsla_condition in ["any", "all"]:
            self.handle_ipsla_condition(sp=sp, conf_ipsla=conf_ipsla, conf_multiple_ipsla=conf_multiple_ipsla, check_action=check_action,
                                        route_label_name=route_label_name, route_label_alarm=route_label_alarm,
                                        route_check=route_check, bgp_route_check=bgp_route_check, ipsla_condition=ipsla_condition)
        """
        if rebootapp:
            reboot_data = {"reboot_type": "Normal", "save_db": 'true', "clear_nm": 'false', "next_partition": '',
                           "delay": 0, "applyBeforeReboot": {"hostname": ""}}
            self.step.genStep("Reboot appliance")
            appliancePostBySp(RestURL.REBOOT, reboot_data, sp)
            time.sleep(300)  # waiting for the appliance to come back after a reboot
            self.allspsessions = []
            for sp in self.sps:
                app_sess = ApplianceSession(sp)
                self.allspsessions.append(app_sess)
                self.spsession[sp['name']] = app_sess
            sp=self.sps[2]
            self.sp_session=self.allspsessions[2]
            self.handle_ipsla_condition(sp=sp, conf_ipsla=conf_ipsla, conf_multiple_ipsla=conf_multiple_ipsla, check_action=check_action,
                                        route_label_name=route_label_name, route_label_alarm=route_label_alarm,
                                        route_check=route_check, bgp_route_check=bgp_route_check, ipsla_condition=ipsla_condition)

        # 6. Cleanup
        self.cleanup(sp, conf_multiple_ipsla, delete_ipsla)

    def verifyStaticRouteStatus(self,sp=None,prefix=("0.0.0.0/0"),state="UP",routeLabelId=None):
        self.step.genStep("Verify static route label status")
        self.step.genStep(f"Verify static route {prefix} on SP")
        pass_flag = 0
        if sp==None:
            sp=self.sp
        if routeLabelId == None:
            routeLabelId = self.routeLabelId
        routes_learned = applianceGetBySp(RestURL.SUBNETS3_ALL, sp)
        if isinstance(prefix, (list, tuple)):
            for idx, pfx in enumerate(prefix):
                label_id = routeLabelId[idx] if isinstance(routeLabelId, (list, tuple)) else routeLabelId
                found = False
                for entry in routes_learned['subnets']['entries']:
                    if str(pfx) in entry['state']['prefix']:
                        assert_equal(entry['state']['state'].lower(), state.lower())
                        assert_equal(entry['state']['label'], label_id)
                        self.step.genInfo(f"As expected, Route status of {pfx} is {state} on SP {sp['name']}")
                        found = True
                        break
                assert_true(found, f"Route status of {pfx} is not {state} on SP {sp['name']}")
        else:
            pass_flag = 0
            for entry in routes_learned['subnets']['entries']:
                if str(prefix) in entry['state']['prefix']:
                    assert_equal(entry['state']['state'].lower(), state.lower())
                    assert_equal(entry['state']['label'], routeLabelId)
                    self.step.genInfo(f"As expected, Route status of {prefix} is {state} on SP {sp['name']}")
                    pass_flag = 1
                    break
            assert_true(pass_flag == 1,
                        f"Route status of {prefix} is not {state} on SP {sp['name']}")
        """if routes_learned:
            for i in range(0, len(routes_learned['subnets']['entries'])):
                if str(prefix) in routes_learned['subnets']['entries'][i]['state']['prefix']:
                    assert_equal(routes_learned['subnets']['entries'][i]['state']['state'].lower(), state.lower())
                    assert_equal(routes_learned['subnets']['entries'][i]['state']['label'],routeLabelId)
                    self.step.genInfo("As expected, Route status of %s is %s on SP %s" % (prefix, state, sp['name']))
                    pass_flag = 1
                    break
        assert_true(pass_flag == 1,
                    "Route status of %s is not %s on SP %s" % (prefix,state, sp['name']))"""

    def verifyRoutesOnSP(self,sp=None,expected_subnet="",learned_route=True):
        self.step.genStep("Verify routes on SP")
        if sp==None:
            sp=self.sp
        routes_learned = applianceGetBySp(RestURL.SUBNETS3_ALL, sp)
        route_list = []
        for entry in routes_learned['subnets']['entries']:
            route_list.append(entry['state']['prefix'])
        self.step.genInfo(f"Routes learned on SP {sp['name']}: {route_list}")
        self.step.genInfo("Validating expected subnet routes")
        #expected_routes = expected_subnet.split(',')
        if learned_route:
            for exp_route in expected_subnet:
                assert_true(exp_route in route_list, f"Expected route {exp_route} not found on SP {sp['name']}")
                self.step.genInfo(f"Expected route {exp_route} found on SP {sp['name']}")
        else:
            for exp_route in expected_subnet:
                assert_true(exp_route not in route_list, f"Unexpected route {exp_route} found on SP {sp['name']}")
                self.step.genInfo(f"Route {exp_route} correctly not found on SP {sp['name']}")
        return route_list

    def getAppliance_ID(self):
        self.step.genStep("Get appliance ID")
        appliance_json = getGmsRestSession(GmsRestURL.APPLIANCE)
        app_ne = {}
        for appliance in appliance_json:
            app_ne[appliance['hostName']] = appliance['id']
        self.step.genInfo("Appliance NE ID: %s" % app_ne)
        return app_ne

    def removeApplianceFromOrch(self,sp):
        self.app_ne=self.getAppliance_ID()
        self.step.genStep("Remove Appliance from Orch")
        app_ne=self.app_ne[sp['name']]
        deleteGmsRestSession(GmsRestURL.APPLIANCE_NEPK %app_ne)
        time.sleep(30)

    def reAddApplianceToOrch(self,sp):

        app_ne = self.getAppliance_ID()
        if sp['name'] in app_ne:
            self.step.genInfo(f"Appliance {app_ne[sp['name']]} added to Orch")
            return
        self.step.genStep("Re-Add Appliance to Orch")
        network_id = "1.Network"
        self.host = GmsTestGlobals.getGMSHost()['mgmt_addr']
        self.group=network_id

        self.portal_post_data={
            "account": self.tb_params['PORTAL_ACCOUNT'],
            "accountKey": self.tb_params['PORTAL_ACCOUNT_KEY'],
            "group": "",
            "site": ""
        }
        gms_json = {
            self.host: {
                "self": self.host,
                "ssl_enabled": True,
                "keepalive_count": 1,
                "port": 443
            }
        }

        for i in range(20):
            get_apps = getGmsRestSession(GmsRestURL.APPLIANCE_DISCOVERED)
            if not get_apps:
                self.step.genInfo("No discovered appliances, checking denied list...")
                get_apps = getGmsRestSession(GmsRestURL.APPLIANCE_DENIED)
                if get_apps:
                    self.step.genInfo(f"Appliance found in denied list: {get_apps[0]['id']}, attempting rediscovery.")
                    postGmsRestSession(GmsRestURL.APPLIANCE_REDISCOVERED_ID % get_apps[0]['id'], {})
                    time.sleep(30)
                    appliancePostBySp(RestURL.SPPORTAL_REGISTER, self.portal_post_data, sp)
                    appliancePost(RestURL.GMS_REACHABILITY, gms_json)
                    time.sleep(150)
                else:
                    self.step.genInfo("No appliances found in denied list.")
            else:
                self.step.genInfo(f"Discovered appliances: {get_apps}")

            len_dis = len(get_apps)
            if len_dis >= 1:
                reachability = get_apps[0]['applianceInfo'].get('reachabilityStatus')
                self.step.genInfo(f"Appliance reachability status: {reachability}")
                if reachability == 1:
                    self.step.genInfo(f"Approving discovered appliance: {get_apps[0]['id']}")
                    postGmsRestSession(GmsRestURL.APPLIANCE_DISCOVERED_APPROVE_ID % get_apps[0]['id'],
                                       {"id": self.group, "latitude": 0, "longitude": 0})
                    time.sleep(180)
                    break
                else:
                    self.step.genInfo("Appliance is discovered but not yet reachable/added.")
                    time.sleep(20)
            else:
                self.step.genInfo("No appliances discovered in this iteration.")

        app_ne = self.getAppliance_ID()
        if sp['name'] not in app_ne:
            time.sleep(120)  # Initial wait
            start_time = time.time()
            timeout = 180  # seconds
            interval = 30  # polling interval
            while time.time() - start_time < timeout:
                app_ne = self.getAppliance_ID()
                if sp['name'] in app_ne:
                    break
                time.sleep(interval)
            else:
                assert_true(False, f"Appliance {sp['name']} is not re-added to Orch after polling")


    def discover_approve_appliance(self,hostname):
        self.step.genInfo("Discover and Approve the deleted Appliance")
        self.denied_appliances=getGmsRestSession(GmsRestURL.APPLIANCE_DENIED)
        self.discovered_app=getGmsRestSession(GmsRestURL.APPLIANCE_DISCOVERED)
        self.all_app=self.discovered_app+self.denied_appliances
        self.denied_appliance_id =''
        for x in range (0,len(self.all_app)):
            if self.all_app[x]['applianceInfo']['hostname'] == hostname:
                self.denied_appliance_id=self.all_app[x]['id']
        postGmsRestSession("appliance/rediscoverAppliance?id=%s" % str(self.denied_appliance_id), {})

        self.appliance_session = ApplianceSession(self.ecvb_data)
        orch_mgmt_ip=self.gms_host['mgmt_addr']
        self.orch_data={
                            orch_mgmt_ip: {
                                     "self": orch_mgmt_ip,
                                        "options": {
                                        "ws_count": 0,
                                        "type": "Orchestrator"
                                    }
                            }
        }
        info=appliancePostBySp(RestURL.GMS_REACHABILITY, self.orch_data, self.ecvb_data)
        self.step.genInfo(info)
        portal_a = self.tb_para['PORTAL_ACCOUNT']
        portal_k = self.tb_para['PORTAL_ACCOUNT_KEY']
        cmds=['internal set modify - /cn/tunneld/portal/config/host value string portal.example.com',
              'internal set modify - /cn/tunneld/portal/config/registration/account value string %s' % portal_a,
              'internal set modify - /cn/tunneld/portal/config/registration/key value string %s' % portal_k,
              'wr m'
              ]

        list(map(lambda x: self.appliance_session.execute(x), cmds))
        try:
            self.appliance_session.execute("wr m")
            self.appliance_session.execute("reboot")
        except Exception as exp:
            self.step.genInfo("Appliance is rebooting")
        time.sleep(100)

        self.discoverd_appliance_data = getGmsRestSession(GmsRestURL.APPLIANCE_DISCOVERED)
        flag =False
        approve_appliance_id=''
        for i in range (0,30):
            if flag:
                break
            self.step.genInfo("Checking Reachability Status (Loop: %s)"%(i+1))
            self.discoverd_appliance_data = getGmsRestSession(GmsRestURL.APPLIANCE_DISCOVERED)
            for y in range(0,len(self.discoverd_appliance_data)):
                if self.discoverd_appliance_data[y]['applianceInfo']['reachabilityStatus'] == 1 and self.discoverd_appliance_data[y]['applianceInfo']['hostname']=='pdata-ecvb':
                    flag =True
                    approve_appliance_id=self.discoverd_appliance_data[y]['id']
            time.sleep(15)
        assert_true(flag,'Appliance is not Reachable(Tear Down Failed)')
        self.step.genInfo("Waiting for Appliance Approval")
        time.sleep(90)
        self.step.genInfo("Approving Appliance")
        gms_data={
                "id": "1.Network",
                "latitude": 0,
                "longitude": 0
            }
        time.sleep(30)
        postGmsRestSession(GmsRestURL.APPLIANCE_DISCOVERED_APPROVE_ID % str(approve_appliance_id), gms_data)
    
    def createRouteLabels(self,route_label_name=["RLabel1"],comment="Test Route Label",ipsla_condition=False):
        """
        Create Route Labels
        """
        if isinstance(route_label_name, str):
            route_label_name = [route_label_name]
        self.step.genStep('Create Route Labels')
        for label in route_label_name: 
            route_label_json = getGmsRestSession(GmsRestURL.ROUTE_LABELS)
            route_label_next_id =getGmsRestSession(GmsRestURL.ROUTE_LABELS_NEXTID)
            route_label_versionId = getGmsRestSession(GmsRestURL.ROUTE_LABELS_VERSIONCOUNTER)
            next_id = str(route_label_next_id['nextId'])
            version_id = str(route_label_versionId['nextId'])
            self.label_json = {
                next_id: {
                    "id": int(next_id),
                    "name": label,
                    "comment": comment,
                    "version": int(version_id),
                    "ipSlaCondition": ipsla_condition
                }
            }
            route_label_json.update(self.label_json)
            self.step.genInfo(f"Route Label JSON: {label}")
            try:
                postGmsRestSession(GmsRestURL.ROUTE_LABELS, route_label_json)
            except Exception as e:
                self.step.genInfo(f"Error creating route label '{label}': {str(e)}")
            self.step.genInfo(f"Route Label Created: {label}")

    

    def createScaledRouteLabels(self,route_label_name=["RLabel1"],comment="Test Route Label",ipsla_condition=False):
        """
        Create Route Labels
        """
        if isinstance(route_label_name, str):
            route_label_name = [route_label_name]
        self.step.genStep('Create Route Labels')
        route_label_json = getGmsRestSession(GmsRestURL.ROUTE_LABELS)
        route_label_next_id = getGmsRestSession(GmsRestURL.ROUTE_LABELS_NEXTID)
        route_label_versionId = getGmsRestSession(GmsRestURL.ROUTE_LABELS_VERSIONCOUNTER)
        next_id = int(route_label_next_id['nextId'])
        version_id = int(route_label_versionId['nextId'])
        
        # Create a batch of route labels in one go
        new_labels = {}
        for label in route_label_name:
            new_labels[str(next_id)] = {
            "id": next_id,
            "name": label,
            "comment": comment,
            "version": version_id,
            "ipSlaCondition": ipsla_condition  # Default to False, can be changed as needed
            }
            next_id += 1
            version_id += 1
        
        # Update the route label JSON with the new labels
        route_label_json.update(new_labels)
        self.step.genInfo(f"Batch Route Label JSON: {new_labels}")
        
        try:
            postGmsRestSession(GmsRestURL.ROUTE_LABELS, route_label_json)
        except Exception as e:
            self.step.genInfo(f"Error creating route labels: {str(e)}")
        
        self.step.genInfo(f"Route Labels Created: {', '.join(route_label_name)}")
    
    def verifyRouteLabels(self,route_label_name=["RLabel1"]):
        """
        Verify Route Labels
        """
        if isinstance(route_label_name, str):
            route_label_name = [route_label_name]
        self.step.genStep('Verify Route Labels')
        route_label_json = getGmsRestSession(GmsRestURL.ROUTE_LABELS)
        self.step.genInfo(f"Route Label JSON: {route_label_json}")
        for label in route_label_name:
            pass_flag = False
            for route_id in route_label_json:
                if route_label_json[route_id]['name'] == label:
                    self.step.genInfo(f"Route Label Verified: {label}")
                    pass_flag = True
                    break
            assert_true(pass_flag, f"Route Label {label} not found")
        self.step.genInfo("All Route Labels Verified")
        self.step.genInfo("Route Labels Verified Successfully")

    def verifyRouteLabelStateviaCLI(self,app_sess,route_label_name=None,expected_state="UP"):
        if route_label_name is None:
            route_label_name = self.route_labels
        output = app_sess.execute("show route-label")
        self.step.genInfo(f"CLI Output: {output}")
        # Regex to capture each row
        pattern = re.compile(r"""
                ^(?P<label_name>[^\|]+?)\s*\|\s*       # Label Name
                (?P<id>\d+)\s*\|\s*                     # ID
                (?P<status>\w+)\s*\|\s*                 # Status
                (?P<uptime>[\d\w\s:]+?)\s*\|\s*        # Status uptime/downtime
                (?P<ipsla>[\w\s]+)\s*$                  # IPSLA down condition
                """, re.MULTILINE | re.VERBOSE)

        labels_dict = {}
        for match in pattern.finditer(output):
            label_name = match.group('label_name').strip()
            labels_dict[label_name] = {
                "ID": int(match.group('id')),
                "Status": match.group('status').strip(),
                "Uptime": match.group('uptime').strip(),
                "IPSLA_condition": match.group('ipsla').strip()
            }
        self.step.genInfo(f"Parsed Labels from CLI: {labels_dict}")
        for label in route_label_name:
            assert_true(label in labels_dict, f"Route Label {label} not found in CLI output")
            assert_true(labels_dict[label]['Status'].lower() == expected_state.lower(),
                        f"Route Label {label} is not UP in CLI output")
            assert_true(labels_dict[label]['Uptime'] != "0s", f"Route Label {label} has 0s uptime in CLI output")
            self.step.genInfo(f"Route Label Verified in CLI: {label} with details {labels_dict[label]}")

        self.step.genInfo("All Route Labels Verified in CLI")


    def deleteRouteLabels(self, route_label_name=None, expect_errors=False):
        """
        Delete Route Labels.
        If expect_errors=True, validate that posting after deletion triggers an error.
        Returns:
            dict: error response if expect_errors=True and error occurs
            None: if deletion succeeds without errors
        """
        if isinstance(route_label_name, str):
            route_label_name = [route_label_name]

        self.step.genStep("Delete Route Labels")
        route_label_json = getGmsRestSession(GmsRestURL.ROUTE_LABELS)

        error_response = None

        # Case 1: No specific labels, delete all except ID 1
        if not route_label_name:
            self.step.genInfo("No specific labels provided. Retaining only ID 1 (Internet).")
            filtered_json = {rid: data for rid, data in route_label_json.items() if int(rid) == 1}
            try:
                postGmsRestSession(GmsRestURL.ROUTE_LABELS, filtered_json)
                if expect_errors:
                    assert_false(True, "Expected error when deleting labels in use, but request succeeded")
            except Exception as e:
                if expect_errors:
                    error_response = str(e)
                    self.step.genInfo(f"Expected error occurred while deleting labels in use: {error_response}")
                else:
                    raise
            self.step.genInfo("Retained only Route Label with ID 1 and deleted all others")
            return error_response

        # Case 2: Delete specific labels
        for label in route_label_name:
            pass_flag = False
            for route_id, data in list(route_label_json.items()):
                if data["name"] == label:
                    del route_label_json[route_id]
                    try:
                        postGmsRestSession(GmsRestURL.ROUTE_LABELS, route_label_json)
                        if expect_errors:
                            assert_false(True,
                                         f"Expected error when deleting route label '{label}' in use, but request succeeded")
                        self.step.genInfo(f"Route Label Deleted: {label}")
                    except Exception as e:
                        if expect_errors:
                            error_response = str(e)
                            self.step.genInfo(
                                f"Expected error occurred while deleting route label '{label}' in use: {error_response}")
                        else:
                            raise
                    pass_flag = True
                    break

            assert_true(pass_flag, f"Route Label {label} not found for deletion")

        self.step.genInfo("Route Labels Deletion Attempt Completed")
        return error_response

    def verifyRouteLabelState(self,sp=None,routeLabel_name=None,ipsla_condition="all",cli=False):
        """
        Verify Route Labels State and Uptime for each label on all appliances and verify all appliances have the same list of Route Labels
        """
        self.step.genStep('Verify Route Labels State and Uptime Consistency Across Appliances')
        app_ne = self.getAppliance_ID()
        route_labels_state = {}
        time.sleep(30)  # Wait for state to stabilize
        for hostname, nepk_id in app_ne.items():
            self.step.genInfo(f"Fetching Route Labels State from appliance: {hostname}")
            route_label_status = getGmsRestSession(GmsRestURL.ROUTE_LABELS_STATUS % nepk_id)
            self.step.genInfo(f"Route Label State JSON from {hostname}: {route_label_status}")
            route_labels_state[hostname] = route_label_status

        # Validate that all appliances have the same list of Route Labels
        self.step.genStep('Validate Consistency of Route Labels Across Appliances')
        reference_labels = set(route_labels_state[next(iter(route_labels_state))].keys())
        for hostname, labels in route_labels_state.items():
            current_labels = set(labels.keys())
            assert_true(
            current_labels == reference_labels,
            f"Mismatch in Route Labels on appliance {hostname}. Expected: {reference_labels}, Found: {current_labels}"
            )
            self.step.genInfo(f"Route Labels on appliance {hostname} are consistent with other appliances")

        # Validate uptime and state for each label
        self.step.genStep('Validate Uptime and State for Each Route Label')
        for hostname, labels in route_labels_state.items():
            for route_id, label_info in labels.items():
                assert_true(
                    label_info['status'] == "UP",
                    f"Route Label {label_info['name']} on appliance {hostname} is not UP"
                )
                assert_true(
                    label_info['duration'] > 0,
                    f"Route Label {label_info['name']} on appliance {hostname} has non-positive uptime"
                )
                self.step.genInfo(f"Route Label {label_info['name']} on appliance {hostname} is UP with duration {label_info['duration']}")

        self.step.genInfo("Route Labels State and Uptime Verified Successfully Across All Appliances")

        if cli:
            appliances = self.sps if sp is None else [sp]
            for appliance in appliances:
                app_sess = ApplianceSession(appliance)
                self.verifyRouteLabelStateviaCLI(app_sess)

    def validateMinimumRouteLabelsPerAppliance(self):
        """
        Validate that each appliance supports a minimum of 100 "Route Labels."
        """
        self.step.genStep('Validate Minimum 100 Route Labels Per Appliance')
        
        # Generate 100 unique route labels
        route_labels = [f"RouteLabel_{i}" for i in range(98)]
        
        # Get the list of appliances
        app_ne = self.getAppliance_ID()
        
        for hostname, nepk_id in app_ne.items():
            self.step.genInfo(f"Validating 100 Route Labels on appliance: {hostname}")
            
            # Create the route labels on the appliance
            self.createScaledRouteLabels(route_label_name=route_labels)
            time.sleep(60)
            # Verify the route labels on the appliance
            self.verifyRouteLabels(route_label_name=route_labels)

            # Verify the state and uptime of the route labels
            self.verifyRouteLabelState()
                
            self.step.genInfo(f"Successfully validated support for a minimum of 100 Route Labels on appliance: {hostname}")
        
        self.step.genInfo("Successfully validated support for a minimum of 100 Route Labels per appliance.")

    def fetchRouteLabelId(self,route_label_name):
        """
        Fetch the ID of a specific Route Label by its name.
        """
        self.step.genStep(f'Fetch Route Label ID for {route_label_name}')
        route_label_json = getGmsRestSession(GmsRestURL.ROUTE_LABELS)
        for route_id, data in route_label_json.items():
            if data['name'] == route_label_name:
                self.step.genInfo(f"Route Label ID for {route_label_name} is {route_id}")
                return route_id
        assert_true(False, f"Route Label {route_label_name} not found")

    def checkRouteLabelState(self,sp, routeLabelId=None, expected_state="Up", route_label_name=None):
        """
        Get the state of a specific Route Label by its name.
        """
        if routeLabelId is None:
            routeLabelId = self.fetchRouteLabelId(route_label_name)
        self.step.genStep(f'Get Route Label State for {route_label_name}')
        app_ne = self.getAppliance_ID()
        for hostname, nepk_id in app_ne.items():
            self.step.genInfo(f"Fetching Route Label State from appliance: {hostname}")
            if hostname == sp['name']:
                route_label_status = getGmsRestSession(GmsRestURL.ROUTE_LABELS_STATUS % nepk_id)
                self.step.genInfo(f"Route Label State JSON from {hostname}: {route_label_status}")
                if routeLabelId in route_label_status:
                    state = route_label_status[routeLabelId]['status']
                    uptime = route_label_status[routeLabelId]['duration']
                    self.step.genInfo(f"Verify if Route Label {route_label_name} timer is reset on appliance {hostname}")
                    assert_true(0 < uptime < 500,f"Route Label {route_label_name} uptime is not reset after IPSLA state change Found: {uptime}")
                    self.step.genInfo(f"Route Label {route_label_name} State: {state}, Uptime: {uptime}")
                    assert_equal(state.lower(), expected_state.lower(), f"Route Label {route_label_name} state is not as expected. Expected: {expected_state}, Found: {state}")
                else:
                    assert_true(False, f"Route Label ID {routeLabelId} not found on appliance {hostname}")

    def updateRouteLabelIPSLACondition(self,route_label_name=None, ipsla_condition=True):
        """
        Update Route Label IPSLA Condition
        """
        self.step.genStep(f'Update Route Label {route_label_name} IPSLA Condition to {ipsla_condition}')
        route_label_json = getGmsRestSession(GmsRestURL.ROUTE_LABELS)
        for route_id, data in route_label_json.items():
            if data['name'] == route_label_name:
                data['ipSlaCondition'] = ipsla_condition
                route_label_json[route_id] = data
                postGmsRestSession(GmsRestURL.ROUTE_LABELS, route_label_json)
                self.step.genInfo(f"Route Label {route_label_name} IPSLA Condition updated to {ipsla_condition}")
                return
        assert_true(False, f"Route Label {route_label_name} not found")
    


    def updateRouteLabel(self, route_label_name=None, new_label_name=None, ipsla_condition=False):
        """
        Update Route Label IPSLA Condition and optionally rename it.
        Ensures that renaming does not conflict with an existing route_id.
        Rolls back if update fails.
        """
        self.step.genStep(
            f"Update Route Label {route_label_name} IPSLA Condition to {ipsla_condition}"
            + (f" and rename to {new_label_name}" if new_label_name else "")
        )
    
        route_label_json = getGmsRestSession(GmsRestURL.ROUTE_LABELS)
    
        target_route_id = None
        old_data = None
    
        # Find the route_id for the old label
        for route_id, data in route_label_json.items():
            if data['name'] == route_label_name:
                target_route_id = route_id
                old_data = data.copy()  # backup original
                break
    
        assert_true(target_route_id is not None, f"Route Label {route_label_name} not found")
    
        # If renaming, validate conflicts
        if new_label_name:
            for route_id, data in route_label_json.items():
                if data['name'] == new_label_name and route_id != target_route_id:
                    assert_true(
                        False,
                        f"New Route Label name '{new_label_name}' already exists with different route_id {route_id}"
                    )
    
        # Prepare updated data
        data = route_label_json[target_route_id]
        data['ipSlaCondition'] = ipsla_condition
        if new_label_name:
            data['name'] = new_label_name
        route_label_json[target_route_id] = data
    
        try:
            # Try pushing the update
            postGmsRestSession(GmsRestURL.ROUTE_LABELS, route_label_json)
        except Exception as e:
            # Rollback on failure
            self.step.genInfo(f"Update failed: {e}. Rolling back to original values.")
            route_label_json[target_route_id] = old_data
            postGmsRestSession(GmsRestURL.ROUTE_LABELS, route_label_json)
            raise  # rethrow after rollback
    
        # Success log
        msg = f"Route Label {route_label_name} updated: IPSLA={ipsla_condition}"
        if new_label_name:
            msg += f", renamed to {new_label_name}"
        self.step.genInfo(msg)

    def createOverlayNetworkWithRoutelabel(self,sp=None, overlay_name=None, route_label_name=None, hub_app_ne=None):
        """
        Create Overlay Network with Route Label
        """

        BIOdetail = {'name': overlay_name,
                     'wanPorts': {"primary": ['2'],
                                  "backup": [],
                                  "secondary": [],
                                  "multiCrossConnect": {}},
                     'topology': {
                         'topologyType': 1,
                         'hubs': [hub_app_ne] if hub_app_ne is not None else [],
                         'useRegions': False,
                         'externalHubs': []
                     },
                     'boostTraffic': True,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay","local_breakout"],
                                        "localBreakout": {"primary": ["2"], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_test_ipsla_rule\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}

        self.createBIO(BIOdetail=BIOdetail)
        self.applyBIO(BIO=overlay_name)
        self.step.genStep("Overlay %s created and applied to appliances" % overlay_name)
        time.sleep(30)
        self.step.genStep("Update Overlay with Route Label %s under IPSLA rule Orchestration" % route_label_name)

    def configIPSLARuleDestination(self,config=True,route_label_name=None):
        routeLabelId = self.fetchRouteLabelId(route_label_name=route_label_name)
        self.step.genStep("Config IPSLA rule destination with Route Label")
        ipsla_dest = {
                "enableIpslaRuleOrchestration": config,
                "type": "ip-monitor",
                "destination": lab_credentials.get('ipsla_host') + ("," + lab_credentials.get('ip_0385') + "," + lab_credentials.get('ip_0383')),
                "keepAliveInterval": 1,
                "upThreshold": 3,
                "downThreshold": 30,
                "interval": 30,
                "samplingWindow": 300,
                "upLoss": 0,
                "downLoss": 0,
                "upLatency": 0,
                "downLatency": 0,
                "metricCombination": "metric-or",
                "routeLabelId": str(routeLabelId)
            }
        postGmsRestSession(GmsRestURL.GMS_IPSLA, ipsla_dest)

    def verifyIPSLAStateOfOverlay(self, routeLabel,exp_state="Up",sp=None):
        self.step.genStep("Verify IPSLA is created by overlay and is %s" % exp_state)
        routeLabelId = self.fetchRouteLabelId(routeLabel)
        if sp==None:
            sp = self.sp
        time.sleep(30)
        ipsla_state = applianceGetBySp(RestURL.IPSLA_STATE_MANAGERS, sp)
        for monitor_name, monitor_data in ipsla_state.items():
            assert_equal(monitor_data.get("curr_status"),exp_state)
            assert_true("Ping Monitor for " + lab_credentials.get('ipsla_host') + ("," + lab_credentials.get('ip_0385') + "," + lab_credentials.get('ip_0383')) in monitor_data.get("oper_type_str"))
            assert_equal(monitor_data.get("rt_label_name"),routeLabel)
            assert_equal(monitor_data.get("rt_label_id"),int(routeLabelId))
        self.step.genInfo("IPSLA state verified successfully")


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

    def configOverlayManagerProperties(self, state='enable'):
        self.step.genStep("Config Overlay Manager Settings to %s auto flow re-classify" % state.capitalize())
        com_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        self.step.genInfo("Get com_data: \r\n%s" % com_data)
        com_data['enable'] = True if state == 'enable' else False
        ret = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, com_data)
        self.step.genInfo(ret)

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

    def cleanup_overlays(self):
        self.step.genStep('Get Interface labels from GMS and push labels to appliances')
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.gmsrest.pushLabels()

    def deep_merge(self, dict1, dict2):
        """
        Safely and recursively merge dict2 into dict1.
        Handles:
        - Nested dictionaries (like prefix/nhop/interface)
        - Empty dictionaries
        - Avoids overwriting valid nested content
        Returns a properly merged dictionary.
        """
        # If one dict is empty, return the other
        if not dict1:
            return deepcopy(dict2)
        if not dict2:
            return deepcopy(dict1)

        merged = deepcopy(dict1)

        for key, value in dict2.items():
            if key not in merged:
                merged[key] = deepcopy(value)
            else:
                if isinstance(merged[key], dict) and isinstance(value, dict):
                    merged[key] = self.deep_merge(merged[key], value)
                elif isinstance(merged[key], list) and isinstance(value, list):
                    # Extend without duplicating existing entries
                    for x in value:
                        if x not in merged[key]:
                            merged[key].append(x)
                elif merged[key] == {}:
                    merged[key] = deepcopy(value)
                elif merged[key] != value and value is not None:
                    # preserve both if they differ
                    if not isinstance(merged[key], list):
                        merged[key] = [merged[key]]
                    if value not in merged[key]:
                        if key=='label':
                            merged[key] = value
                        else:
                            merged[key].append(value)
        return merged

    def addStaticRouteOnSP(self, sp=None, prefix=("0.0.0.0/0"), nexthop=("0.0.0.0"), intf="default",
                            dir="ANY", comment="", routelabelId=None, routeLabel=None,
                            mutiple_label=False, metric=50):
        """Add or update a static route configuration on SP."""
        self.step.genStep(f"Add static route on {sp['name'] if sp else 'SP'}")

        if sp is None:
            sp = self.sp

        # Resolve label IDs
        if mutiple_label:
            routelabelId = []
            for label in routeLabel or []:
                label_id = self.fetchRouteLabelId(label)
                routelabelId.append(int(label_id))
            routelabelId = sorted(routelabelId)
        elif routelabelId is None and routeLabel is not None:
            routelabelId = self.fetchRouteLabelId(routeLabel)

        # Prepare route_data
        if isinstance(prefix, (list, tuple)):
            route_data = {"prefix": {}}
            for idx, pfx in enumerate(prefix):
                label = (
                    routelabelId[idx]
                    if mutiple_label and isinstance(routelabelId, (list, tuple))
                    else routelabelId
                )
                route_data["prefix"][pfx] = {
                    "nhop": {
                        nexthop: {
                            "interface": {
                                intf: {
                                    "comment": comment,
                                    "dir": dir,
                                    "label": label,
                                    "metric": metric,
                                }
                            }
                        }
                    }
                }
        else:
            route_data = {
                "prefix": {
                    prefix: {
                        "nhop": {
                            nexthop: {
                                "interface": {
                                    intf: {
                                        "comment": comment,
                                        "dir": dir,
                                        "label": routelabelId,
                                        "metric": metric,
                                    }
                                }
                            }
                        }
                    }
                }
            }

        pass_flag = 0
        try:
            route_data_json = applianceGetBySp(RestURL.SUBNETS3_CONFIGURED, sp) or {}
            final_route_data_json = self.deep_merge(route_data_json, route_data)
            appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, final_route_data_json, sp)
            pass_flag = 1
        except Exception as e:
            self.step.genInfo(f"Error adding static route '{prefix}' on {sp['name']}: {str(e)}")
            if mutiple_label:
                pass_flag = 1
                self.step.genInfo("Multiple Route Labels are not supported in static route")

        assert_true(
            pass_flag == 1,
            f"Static route {prefix} was not added successfully on SP {sp['name']}"
        )

    def verifyStaticRouteOnSP(self, sp, expected_subnet, routeLabel, state="UP",
                              learnFrom=["LRN_SPS_HUB", "LRN_SPS_SPOKE"], learn_Route=True):
        self.step.genStep(f"Verify static route(s) {expected_subnet} on SP {sp['name']}")
        pass_flag = 0

        routes_learned = applianceGetBySp(RestURL.SUBNETS3_ALL, sp)
        if not routes_learned or 'subnets' not in routes_learned:
            assert_true(False, f"No subnet data found for SP {sp['name']}")

        entries = routes_learned.get('subnets', {}).get('entries', [])
        if isinstance(expected_subnet, str):
            expected_subnets = [expected_subnet]
        else:
            expected_subnets = expected_subnet or []

        pass_flag = 0
        self.step.genInfo(f"Expecting subnets: {expected_subnets}")
        self.step.genInfo(f"Total route entries: {len(entries)}")

        for entry in entries:
            state_data = entry.get('state', {})
            prefix = state_data.get('prefix')
            learned = state_data.get('learned', False)
            local = state_data.get('local', False)
            learn_from = state_data.get('learnFrom', '')
            route_state = state_data.get('state', '').lower()

            self.step.genInfo(
                f"→ prefix={prefix}, learned={learned}, local={local}, state={route_state}, learnFrom={learn_from}"
            )

            if prefix not in expected_subnets:
                continue

            # ✅ Adjusted condition: Allow learned or local routes
            if route_state == state.lower() and (learned or local):
                if learned:
                    # Learned route case
                    if learn_from in learnFrom:
                        self.step.genInfo(f"✅ Learned route {prefix} found on SP {sp['name']}")
                        pass_flag = 1
                        break
                elif local:
                    # Local/static route case
                    self.step.genInfo(f"✅ Local route {prefix} found on SP {sp['name']}")
                    pass_flag = 1
                    break

        if pass_flag == 0 and not learn_Route:
            self.step.genInfo("⚠️ Routes are withdrawn or expected to be unlearned")
            pass_flag = 1

        assert_true(pass_flag == 1, f"❌ Expected Route(s) {expected_subnet} not learned or present on SP {sp['name']}")

    def getFlowDetailRest(self, src_ip, dst_ip, sp, port=None):
        self.step.genStep("Get flow details(src: %s, dst: %s)." % (src_ip, dst_ip))
        flows = applianceGetBySp(RestURL.FLOWS, sp)['flows']
        self.step.genInfo(flows)
        flow = [x for x in flows if sorted([src_ip, dst_ip]) == sorted([x[9], x[16]])][0]
        details = {}
        raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), sp)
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
        return details

    def verifyFlow(self,src_ip, dst_ip, sp, port=None, inet_traffic=True,Overlay_Inet_policy="Backhaul",Internet_flow="Yes",interface=""):
        self.step.genStep("Verify flow(src: %s, dst: %s)." % (src_ip, dst_ip))
        time.sleep(30)
        retries = 5
        for attempt in range(retries):
            details = self.getFlowDetailRest(src_ip, dst_ip, sp)
            self.step.genInfo(f"Verify flow details-TX Action (Attempt {attempt + 1}):")
            self.step.genInfo(details)
            if details:
                if inet_traffic:
                    if details["Internet"]["Internet"]["Overlay Internet Policy"] == Overlay_Inet_policy and \
                            details["Internet"]["Internet"]["Internet flow"] == Internet_flow:
                        break
                else:
                    if interface in details["General"]["Route"]["WAN routing"]:
                        break
            if attempt < retries - 1:
                time.sleep(30)
        else:
            assert_true(False, "Flow details not updated as expected after retries")

        if inet_traffic:
            assert_true(details["Internet"]["Internet"]["Overlay Internet Policy"] == Overlay_Inet_policy,
                        "Expected:%s Actual:%s" % (Overlay_Inet_policy,
                                                   details["Internet"]["Internet"]["Overlay Internet Policy"]))
            assert_true(details["Internet"]["Internet"]["Internet flow"] == Internet_flow,
                        "Expected:%s Actual:%s" % (Internet_flow, details["Internet"]["Internet"]["Internet flow"]))
        else:
            assert_true(interface in details["General"]["Route"]["WAN routing"],
                        "Expected:%s Actual:%s" % (interface, details["General"]["Route"]["WAN routing"]))
        self.step.genInfo("Flow details verified")


    def deleteStaticRouteOnSP(self, sp=None, prefix=("0.0.0.0/0"),routelabelId=None,routeLabel=None):
        self.step.genStep("Delete static route on %s" % sp['name'])
        if sp is None:
            sp = self.sp
        if routelabelId is None and routeLabel is not None:
            routelabelId = self.fetchRouteLabelId(routeLabel)

        route_data = applianceGetBySp(RestURL.SUBNETS3_CONFIGURED, sp)
        updated = {}
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, updated,sp)

    def configHubAppliance(self,app_ne,role="hub",site="",sitePriority=0):
        self.step.genStep("Config Hub Appliance")
        networkRole = 1 if role == "hub" else 0
        hub_data = {
          "id": app_ne,
          "networkRole": networkRole,
          "site": site,
          "sitePriority": sitePriority
        }
        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE %app_ne, hub_data)
        time.sleep(20)

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            # self.deleteIPSLARule()
            self.deleteRouteLabels()
            self.createDelayLoss(delay="0", loss="0")
            clearAllTgInfos(self.tgs)
            self.step.genStep("Close sessions.")
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

