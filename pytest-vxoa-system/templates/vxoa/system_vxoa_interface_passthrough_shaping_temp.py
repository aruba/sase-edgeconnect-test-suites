from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import re

class SystemVxoaIntPassthroughShapeTemp(FlowsHelpers, object):
    """
    Steps of this template:
    1. Apply Tunnel if needed
    2. Check interface passthrough tunnels if required
    3. Enable shaping QOS rules if required
    4. Configure policy maps if required
    5. Send traffic and verify shaping effect on Interface tunnel passthrough tunnels

    author: srath
    """
    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.step.genStep("Started Initial setup")
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.gms_rest = GmsRest()
        self.ol_fallback_bestroute = self.drive_data['overlays'][0]
        self.ol_fallback_drop = self.drive_data['overlays'][1]
        self.ol_fallback_mpls = self.drive_data['overlays'][2]
        self.ol_fallback_inet = self.drive_data['overlays'][3]
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.wanem_ip = self.tb_params['WANEM_DPIP3']
        self.sp_datapath_ip = self.tb_params['SP3_APPIP']
        self.wanem_session = session.Wan_Emulator(ApMgmGlobals.getTestbed().WEs()[0])
        self.sps= ApMgmGlobals.getallAppliance()
        self.allspsessions = []
        self.spsession = {}
        for sp in self.sps:
            app_sess = ApplianceSession(sp)
            self.allspsessions.append(app_sess)
            self.spsession[sp['name']] = app_sess
        self.tunnelspsessions = [self.allspsessions[0], self.allspsessions[2]]
        self.tunnelUpCount = 8
        self.intlabels = self.drive_data['intlabels']
        self.src_sess = None
        self.overlays = self.drive_data['overlays']
        self.proto = "udp"
        self.flow_count = 1
        self.flow_index = 0
        self.step.genStep("Testcase specific initialization started")
        self.sp = self.sps[2]
        self.port_qos_map = {'5781': '1', '1503': '2', '5631': '3', '2401': '4', '500': '1'}
        self.ports = list(self.port_qos_map.keys())
        self.wanshaper_qos_bytes = {"0": 1.6, "1": 1.2, "2": 0.8, "3": 0.4}
        self.intshaper_qos_bytes = {"0": 0.3, "1": 0.6, "2": 0.9, "3": 1.2}
        self.wanshaper_maxbw = 4000
        self.intshaper_maxbw = 3000
        self.wanshaper_expected_maxbw_mb = 4.0 # for overlay
        self.intshaper_expected_maxbw_mb = 4.0  # for overlay
        self.udp_ports = ['5781', '1503', '5631', '2401']
        self.tcp_ports = []
        self.ports = self.udp_ports
        self.traffic_protocol = "udp"
        self.init() # Testcase specific init will override this
        self.step.genStep("Testcase specific initialization done")
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        if self.src_sess == None:
            self.src_sess = self.tgs[0]['tgsess']
            self.src_ip = self.tgs[0]['datapath_ip']
        self.dst_ip = self.tgs[1]['datapath_ip']
        self.resetFlows()
        self.step.genStep("Completed Initial setup")

    def applyOverlays(self, overlay=None, nepk=None):
        """
        Apply overlay to appliances
        """
        self.gms_rest.removeApplyOverlay()
        apply_overlay = {overlay: nepk}
        self.step.genStep("Apply %s overlay and check tunnels." % overlay)
        overlays = self.gms_rest.getOverlays()
        for ol, nepk in list(apply_overlay.items()):
            id = None if ol == None else [x for x in overlays if x['name'] == ol][0]['id']
            if nepk != None:
                app_rest = getGmsRestSession(GmsRestURL.APPLIANCE)
                for i, ne in enumerate(nepk):
                    nepk[i] = [x for x in app_rest if x['hostName'].lower().endswith(ne)][0]['id']
            self.gms_rest.addApplyOverlays(nepk=nepk, overlayid=id)
        self.verifyTunnelsUpCount([self.tunnelspsessions[1]], self.tunnelUpCount, interval=10, passthroughinclude=True)

    def verifyIntPassthroughTunnel(self, spsessions=None, inttype="wan", intlabels=None):
        self.step.genStep("Verify Interface passthrough tunnels.")
        if spsessions is None:
            spsessions = self.tunnelspsessions
        if intlabels is None:
            intlabels = self.intlabels
        for sess in spsessions:
            sess.execute("no cli session paging enable")
            response = sess.execute("show tunnel brief")
            for intlabel in intlabels:
                if inttype in intlabels:
                    pattern = "Tunnel Passthrough_" + intlabel
                    assert_true(pattern in response, "Expected interface passthrough tunnels are not present")

    def addqos(self, sp=None, qosdata=None, protocol=None):
        self.step.genStep("Add Required QoS rules.")
        if sp is None:
            sp = self.sp
        if protocol is None:
            protocol = self.traffic_protocol
        if qosdata is None:
            qosdata = {
                      "options": {
                        "merge": "false",
                        "activeMap": "map1",
                        "templateApply": "false"
                      },
                      "data": {
                        "map1": {
                          "prio": {
                            "10": {
                              "set": {
                                "0": {
                                  "traffic_class": 1,
                                  "self": 0,
                                  "lan_qos": "trust-lan",
                                  "wan_qos": "trust-lan"
                                }
                              },
                              "match": {
                                "0": {
                                  "acl": "",
                                  "protocol": protocol,
                                  "dst_port": 5781
                                }
                              },
                              "comment": ""
                            },
                            "20": {
                              "set": {
                                "0": {
                                  "traffic_class": 2,
                                  "self": 0,
                                  "lan_qos": "trust-lan",
                                  "wan_qos": "trust-lan"
                                }
                              },
                              "match": {
                                "0": {
                                  "acl": "",
                                  "protocol": protocol,
                                  "dst_port": 1503
                                }
                              },
                              "comment": ""
                            },
                            "30": {
                              "set": {
                                "0": {
                                  "traffic_class": 3,
                                  "self": 0,
                                  "lan_qos": "trust-lan",
                                  "wan_qos": "trust-lan"
                                }
                              },
                              "match": {
                                "0": {
                                  "acl": "",
                                  "protocol": protocol,
                                  "dst_port": 5631
                                }
                              },
                              "comment": ""
                            },
                            "40": {
                              "set": {
                                "0": {
                                  "traffic_class": 4,
                                  "self": 0,
                                  "lan_qos": "trust-lan",
                                  "wan_qos": "trust-lan"
                                }
                              },
                              "match": {
                                "0": {
                                  "acl": "",
                                  "protocol": protocol,
                                  "dst_port": 2401
                                }
                              },
                              "comment": ""
                            }
                          }
                        }
                      }
                    }
        appliancePostBySp(RestURL.QOS_MAPS, qosdata, sp)

    def addwanshaper(self, sp=None, enable="true", shaperdata=None, max_bandwidth=None):
        self.step.genStep("Add Total WAN shaper rules.")
        if sp is None:
            sp = self.sp
        if max_bandwidth is None:
            max_bandwidth = self.wanshaper_maxbw
        if shaperdata is None:
            shaperdata = {
                "wan": {
                    "max_bw": max_bandwidth,
                    "enable": enable,
                    "traffic-class": {
                        "1": {
                            "min_bw": 40,
                            "min_bw_abs": 1600,
                            "max_bw_abs": 1600,
                            "priority": 1,
                            "excess": 1,
                            "name": "tc1"
                        },
                        "2": {
                            "min_bw": 30,
                            "min_bw_abs": 1200,
                            "max_bw_abs": 1200,
                            "priority": 2,
                            "excess": 1,
                            "name": "tc2"
                        },
                        "3": {
                            "min_bw": 20,
                            "min_bw_abs": 800,
                            "max_bw_abs": 800,
                            "priority": 3,
                            "excess": 1,
                            "name": "tc3"
                        },
                        "4": {
                            "min_bw": 10,
                            "min_bw_abs": 400,
                            "max_bw_abs": 400,
                            "priority": 4,
                            "excess": 1,
                            "name": "tc4"
                        }

                    }
                }
            }
        appliancePostBySp(RestURL.SHAPERS, shaperdata, sp)

    def addintshaper(self, sp=None, enable="false", int="wan0", shaperdata=None, max_bandwidth=None):
        self.step.genStep("Add Interface shaper rules.")
        if sp is None:
            sp = self.sp
        if max_bandwidth is None:
            max_bandwidth = self.intshaper_maxbw
        if shaperdata is None:
            shaperdata = {
                "max_bw": max_bandwidth,
                "enable": enable,
                "traffic-class": {
                    "1": {
                        "min_bw": 10,
                        "min_bw_abs": 300,
                        "max_bw_abs": 300,
                        "priority": 1,
                        "excess": 1,
                        "name": "tc1-" + int
                    },
                    "2": {
                        "min_bw": 20,
                        "min_bw_abs": 600,
                        "max_bw_abs": 600,
                        "priority": 2,
                        "excess": 1,
                        "name": "tc2-" + int
                    },
                    "3": {
                        "min_bw": 30,
                        "min_bw_abs": 900,
                        "max_bw_abs": 900,
                        "priority": 3,
                        "excess": 1,
                        "name": "tc3-" + int
                    },
                    "4": {
                        "min_bw": 40,
                        "min_bw_abs": 1200,
                        "max_bw_abs": 1200,
                        "priority": 4,
                        "excess": 1,
                        "name": "tc4-" + int
                    }
                }
            }
        IntShaperAPI = RestURL.SHAPERS + "/" + int
        appliancePostBySp(IntShaperAPI, shaperdata, sp)

    def addpolicyroute(self, sp=None, spsession=None, passthrough_tunnel="", map="map1", default=False):
        self.step.genStep("Add policy route for passthrough tunnels.")
        if sp is None:
            sp = self.sp
        if default:
            policyroute_data = {
                "options": {
                    "activeMap": "map1"
                },
                "data": {
                    "map1": {
                        "self": "map1",
                        "prio": {
                            "65535": {
                                "self": 65535,
                                "comment": "",
                                "gms_marked": "false",
                                "match": {
                                    "0": {
                                        "self": 0,
                                        "acl": ""
                                    }
                                },
                                "set": {
                                    "0": {
                                        "self": 0,
                                        "auto_ena": "true",
                                        "auto_mod": "default",
                                        "auto_overlay": 0,
                                        "auto_prefif": "none",
                                        "down_action": "pass-through",
                                        "drop_ena": "false",
                                        "passthru_ena": "false",
                                        "passthru_shape_ena": "true",
                                        "peer": "",
                                        "tun_pri": ""
                                    }
                                }
                            }
                        }
                    }
                }
            }
        else:
            if spsession is None:
                spsession = self.tunnelspsessions[1]
            spsession.execute("no cli session paging enable")
            response = spsession.execute("show tunnel brief")
            assert_true(passthrough_tunnel in response, "Expected Tunnel not found")
            pattern = 'Tunnel ' + passthrough_tunnel + r'.*'
            tun_name = re.search(pattern, response).group()
            assert_true("passThrough_" in tun_name, "Expected passthrough tunnel name not found")
            tun_id = ((tun_name.split(" ")[1]).split("(")[1]).split(")")[0]
            policyroute_data = {
                "options": {
                    "merge": "true",
                    "activeMap": map,
                    "templateApply": "false"
                  },
                  "data": {
                    map: {
                      "self": map,
                      "prio": {
                        "10": {
                          "self": 10,
                          "comment": "",
                          "gms_marked": "false",
                          "match": {
                            "0": {
                              "acl": ""
                            }
                          },
                          "set": {
                            "0": {
                              "self": 0,
                              "auto_ena": "false",
                              "auto_mod": "default",
                              "auto_overlay": 0,
                              "auto_prefif": "none",
                              "down_action": "pass-through",
                              "drop_ena": "false",
                              "passthru_ena": "false",
                              "passthru_shape_ena": "true",
                              "peer": "",
                              "tun_pri": tun_id
                            }
                          }
                        }
                      }
                    }
                  }
                }
        appliancePostBySp(RestURL.ROUTE_MAPS, policyroute_data, sp)

    def delpolicyroute(self, sp=None, mapname="map2"):
        self.step.genStep("delete policy route.")
        if sp is None:
            sp = self.sp
        api = RestURL.ROUTE_MAPS + "/" + mapname
        applianceRestDeleteBySp(api, sp)

    def changetunnelstate(self, spsession=None, tunnel="", state="down"):
        self.step.genStep("Change tunnel %s state to %s" % (tunnel, state))
        if spsession is None:
            spsession = self.tunnelspsessions[1]
        spsession.execute("no cli session paging enable")
        response = spsession.execute("show tunnel brief")
        assert_true(tunnel in response, "Expected Tunnel not found")
        pattern = tunnel + r'.*'
        tun_name = re.search(pattern, response).group()
        tun_id = ((tun_name.split(" ")[0]).split("(")[1]).split(")")[0]
        command = "interface tunnel " + tun_id + " admin " + state
        spsession.execute(command)

    def changeinterfacestate(self, spsession=None, int="", state="down"):
        self.step.genStep("Change Interface %s state to %s" % (int, state))
        if spsession is None:
            spsession = self.tunnelspsessions[1]
        spsession.execute("no cli session paging enable")
        if state == "down":
            command = "interface " + int + " shutdown"
        if state == "up":
            command = "no interface " + int + " shutdown"
        spsession.execute(command)

    def verifyqosstat(self, sp=None, type="trafficClass", qos_vals=["0","1","2","3"], filter="3", shaper_type="wan_shaper"):
        self.step.genStep("Verify Real time stats for shaped traffic.")
        global expected_tx_mb
        if sp is None:
            sp = self.sp
        for val in qos_vals:
            stat_data = {"type": type, "name": val, "filter": filter}
            qos_data = appliancePostBySp(RestURL.REALTIME_STATS, stat_data, sp)
            qos_tx_bytes = qos_data["WTX_BYTES"][0][1]
            qos_tx_mb = round((float(qos_data["WTX_BYTES"][0][1]) / 125000),1)
            if shaper_type == "wan_shaper":
                expected_tx_mb = self.wanshaper_qos_bytes[val]
            if shaper_type == "int_shaper":
                expected_tx_mb = self.intshaper_qos_bytes[val]
            self.step.genInfo("Qos Tx in Mb, actual: %s, expected: %s for qos-class %s." % (str(qos_tx_mb), str(expected_tx_mb), str(int(val)+1)))
            assert_equal(qos_tx_mb, expected_tx_mb)

    def verifyintstat(self, sp=None, type="interface", int="wan0", filter="3", expected_tx_mb = 0.0):
        self.step.genStep("Verify Max bw for specific interface.")
        if sp is None:
            sp = self.sp
        stat_data = {"type": type, "name": int, "filter": filter}
        int_data = appliancePostBySp(RestURL.REALTIME_STATS, stat_data, sp)
        int_tx_mb = round((float(int_data["TX_BYTES"][0][1]) / 125000), 1)
        self.step.genInfo("Interface Tx in Mb, actual: %s, expected: %s for interface %s." % (
            str(int_tx_mb), str(expected_tx_mb), int))
        assert_equal(int_tx_mb, expected_tx_mb)

    def verifyFlowsCount(self, expected, loops=10, interval=10, ports=None, protocol=None, sp=None, src_ip=None, dst_ip=None):
        """
        Verify count for flow with specified src/dst ips and port is as expected.
        """
        if src_ip is None:
            src_ip = self.src_ip
        if dst_ip is None:
            dst_ip = self.dst_ip
        if sp is None:
            sp = self.sp
        if ports is None:
            ports = self.ports

        self.step.genInfo("Verify %s flows are generated(src: %s, dst:%s, ports: %s)." % (expected, src_ip, dst_ip, ports))
        for i in range(loops):
            self.step.genInfo("looping")
            flows_rest = applianceGetBySp(RestURL.FLOWS, sp)['flows']
            self.step.genInfo(flows_rest)
            self.flows = []
            if ports is None:
                self.flows += [x for x in flows_rest if sorted([src_ip, dst_ip]) == sorted([x[9], x[16]])]
            else:
                for port in ports:
                    self.flows += [x for x in flows_rest if port in [str(x[10]), str(x[17])] and sorted([src_ip, dst_ip]) == sorted(
                            [x[9], x[16]])]
            if protocol != None:
                self.flows = [x for x in self.flows if protocol == x[26]]
            if expected is None:
                return True
            elif expected == 0:
                assert_equal(len(self.flows), expected, "Found %s flows. Expected %s flows." % (str(len(self.flows)), str(expected)))
                return True
            if len(self.flows) >= expected:
                return True
            else:
                self.step.genInfo("Found %s flows. Expected %s flows." % (str(len(self.flows)), str(expected)))
            logging.info("---------Loop %s: %s." % (i + 1, self.flows))
            time.sleep(interval)
        return False

    def getFlowDetailRest(self, port, index=0, src_ip=None, dst_ip=None, sp=None):
        """
        Get flow details from rest api by specifying src/dst ip and port.
        """
        if src_ip is None:
            src_ip = self.src_ip
        if dst_ip is None:
            dst_ip = self.dst_ip
        if sp is None:
            sp = self.sp

        self.step.genInfo("Get flow details(src: %s, dst: %s, port: %s)." % (src_ip, dst_ip, port))
        flow = sorted(self.flows, key=lambda x: x[0])[index]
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
                            details[tab][sec][str(key).strip()] = ' '.join(str(dtl[key]).replace('<br>', ' ').split())
        self.step.genInfo("Flow Detail Rest info: %s" % details)
        return details

    def verifyFlowDetail(self, src=None, src_ip=None, dst_ip=None, sp=None, ports=[], verify_qos=True, verify_route_policy=False, verify_sa_map_qos=False):
        """
        Verify flow detail for shaped traffic
        """
        self.step.genStep("Verify flows for shaped traffic.")
        if src_ip is None:
            src_ip = self.src_ip
        if src == "sp":
            src_ip = self.sp_datapath_ip
        if dst_ip is None:
            dst_ip = self.dst_ip
        if sp is None:
            sp = self.sp
        if not ports:
            ports = self.ports

        for i, port in enumerate(ports):
            assert_true(self.verifyFlowsCount(self.flow_count, ports=[port], src_ip=src_ip, dst_ip=dst_ip, sp=sp))
            act_details = self.getFlowDetailRest(port, self.flow_index, src_ip=src_ip, dst_ip=dst_ip, sp=sp)['General']
            if verify_qos:
                expected_class = self.port_qos_map[port]
                self.step.genInfo("Traffic Class Configured, actual: %s, expected: %s." % (
                    act_details['QoS']['Traffic Class Configured'], expected_class))
                assert_equal(act_details['QoS']['Traffic Class Configured'], expected_class)
            if verify_route_policy:
                expected_route_policy = '10'
                self.step.genInfo("Route-policy, actual: %s, expected: %s." % (
                    act_details['Route']['Priority in Map'], expected_route_policy))
                assert_equal(expected_route_policy, act_details['Route']['Priority in Map'])
                self.step.genInfo("Auto-opt Status, actual: %s, expected: %s." % (
                    act_details['Route']['Auto-opt Status'], "Policy Routed"))
                assert_equal("Policy Routed", act_details['Route']['Auto-opt Status'])
            if verify_sa_map_qos:
                expected_class = self.port_qos_map[port]
                self.step.genInfo("Traffic Class Configured, actual: %s, expected: %s." % (
                    act_details['QoS']['Traffic Class Configured'], expected_class))
                assert_not_equal(act_details['QoS']['Traffic Class Configured'], expected_class)


    def resetFlows(self, sps=[]):
        """
        Reset all flows and remove overlays
        """
        if not sps:
            sps = self.sps
        self.step.genStep("Reset flows.")
        for sp in sps:
            self.spsession[sp['name']].execute("active-flows reset-all")
        time.sleep(3)

    def tearDown(self):
        try:
            self.step.genStep("Restore settings as part of Tear down process.")
            if self.src_sess != None:
                self.gms_rest.removeApplyOverlay()
                self.resetFlows()
                self.changeinterfacestate(int="wan0", state="up")
                #self.stopTraffic(src_sess=self.traffic_src_sess, dst_sess=self.traffic_dst_sess)
                self.src_sess.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def sendTraffic(self, sp=None, src=None, dst=None, dst_dev='wanem', ping=False, tcp_ports=None, udp_ports=None, bandwidth='7M', all_tg_info=None):
        """
        Send icmp, tcp, udp traffic from src tg to either wanem or dst tg
        author:srath
        """
        self.step.genStep("Send Traffic.")
        if src is None:
            src = self.tgs[0]
            src_sess = src['tgsess']
            src_ip = src['datapath_ip']
        if src == "sp":
            if sp is None:
                sp = self.sp
            src_sess = self.spsession[sp['name']]
            src_ip = self.sp_datapath_ip
            applianceCliToShell(src_sess)
        if dst_dev == "wanem":
            dst_sess = self.wanem_session
            dst_ip = self.wanem_ip
        if dst_dev == "tg":
            dst = self.tgs[1]
            dst_sess = dst['tgsess']
            dst_ip = dst['datapath_ip']
        if udp_ports is None:
            udp_ports = self.udp_ports
        if tcp_ports is None:
            tcp_ports = self.tcp_ports

        self.step.genInfo("Send traffic from %s to %s" % (src_ip, dst_ip))
        if ping:
            logging.info("Send ping traffic, src: %s, dst: %s." % (src_ip, dst_ip))
            src_sess.execute("nohup ping %s > /dev/null &" % dst_ip)
        if udp_ports:
            for port in udp_ports:
                logging.info("Send udp traffic, src: %s, dst: %s, port: %s." % (src_ip, dst_ip, port))
                dst_sess.execute("nohup iperf -s -p %s -u > /dev/null &" % port)
                src_sess.execute("nohup iperf -c %s -p %s -u -b %s -t 600 > /dev/null &" % (dst_ip, port, bandwidth))
        if tcp_ports:
            for port in tcp_ports:
                logging.info("Send tcp traffic, src: %s, dst: %s, port: %s." % (src_ip, dst_ip, port))
                dst_sess.execute("nohup iperf -s -p %s > /dev/null &" % port)
                src_sess.execute("nohup iperf -c %s -p %s -b %s -t 600 > /dev/null &" % (dst_ip, port, bandwidth))
        if src == "sp":
            applianceShellToCli(src_sess)
        return src_sess, dst_sess

    def stopTraffic(self, src=None, src_sess=None, dst_sess=None):
        """
        Stop icmp, tcp, udp traffic from src tg to either wanem or dst tg
        author:srath
        """
        if src == "sp":
            applianceCliToShell(src_sess)
        self.step.genStep("Stop all traffic")
        command = "kill -9 `ps -ef | grep iperf | awk '{print $2}'`"
        src_sess.execute(command)
        dst_sess.execute(command)
        if src == "sp":
            applianceShellToCli(src_sess)


    def systemVxoaIntPassShape(self, sp=None, tgsession=None, apply_overlay=True, overlay=None, check_wan_pass_tunnel=False, check_lan_pass_tunnel=False, add_qos=True, enable_wan_shaper=False, enable_int_shaper=False, disable_int_shaper=False, send_passthrough_traffic=False, send_tunnel_traffic=False, verify_qos_shaping=True, verify_interface_stat=False, add_route_policy=False, passthrough_tunnel="", stoptraffic=True, verify_sa=False, rebootapp=False):
        if sp is None:
            sp = self.sp
        if tgsession is None:
            tgsession = self.src_sess
        if overlay is None:
            overlay = self.ol_fallback_bestroute
        if apply_overlay:
            self.applyOverlays(overlay=overlay)
        if check_wan_pass_tunnel:
            self.verifyIntPassthroughTunnel(inttype="wan")
        if check_lan_pass_tunnel:
            self.verifyIntPassthroughTunnel(inttype="lan")
        if add_qos:
            self.addqos(sp=sp)
        if add_route_policy:
            assert_false(passthrough_tunnel == "","Passthrough tunnel name required to create route policy")
            self.addpolicyroute(passthrough_tunnel=passthrough_tunnel)
        if enable_wan_shaper:
            self.addwanshaper(sp=sp)
        if enable_int_shaper:
            self.addintshaper(sp=sp, enable="true")
        if disable_int_shaper:
            self.addintshaper(sp=sp, enable="false")
        if send_passthrough_traffic:
            if verify_sa:
                (self.traffic_src_sess, self.traffic_dst_sess) = self.sendTraffic(src="sp", dst_dev='wanem')
            else:
                (self.traffic_src_sess, self.traffic_dst_sess) = self.sendTraffic(dst_dev='wanem')
            time.sleep(60)
            if add_route_policy:
                self.verifyFlowDetail(dst_ip=self.wanem_ip, verify_route_policy=True)
            elif verify_sa:
                self.verifyFlowDetail(src="sp", dst_ip=self.wanem_ip, verify_qos=False, verify_sa_map_qos=True)
            else:
                self.verifyFlowDetail(dst_ip=self.wanem_ip)
        if send_tunnel_traffic:
            (self.traffic_src_sess, self.traffic_dst_sess) = self.sendTraffic(dst_dev='tg')
            time.sleep(40)
            if add_route_policy:
                self.verifyFlowDetail(dst_ip=self.dst_ip, verify_route_policy=True)
            else:
                self.verifyFlowDetail(dst_ip=self.dst_ip)
        if verify_qos_shaping:
            time.sleep(30)
            if enable_wan_shaper:
                self.verifyqosstat(sp=sp, shaper_type="wan_shaper")
            if enable_int_shaper:
                self.verifyqosstat(sp=sp, shaper_type="int_shaper")
        if verify_interface_stat:
            time.sleep(30)
            if enable_wan_shaper:
                self.verifyintstat(expected_tx_mb=self.wanshaper_expected_maxbw_mb)
            if enable_int_shaper:
                self.verifyintstat(expected_tx_mb=self.intshaper_expected_maxbw_mb)
        if stoptraffic:
            if verify_sa:
                src = "sp"
            else:
                src = None
            self.stopTraffic(src=src, src_sess=self.traffic_src_sess, dst_sess=self.traffic_dst_sess)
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
            self.tunnelspsessions = [self.allspsessions[0], self.allspsessions[2]]

