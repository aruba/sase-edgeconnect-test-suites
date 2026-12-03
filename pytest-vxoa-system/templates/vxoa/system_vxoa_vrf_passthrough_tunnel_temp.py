from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
import lab_credentials
import re

class SystemVrfPassThroughTunnelTemp(SystemVxoaVRFTemp, FlowsHelpers):
    """
    This is a VRF template for Pass through Tunnel use cases
    author: Natasha
    """
    def init(self):
        pass

    def setUp(self):
        self.vrf_init()
        #'''
        self.sps = ApMgmGlobals.getallAppliance()
        self.sp1 = ApMgmGlobals.getApplianceByIndex('a')
        self.sp2 = ApMgmGlobals.getApplianceByIndex('b')
        self.sp3 = ApMgmGlobals.getApplianceByIndex('c')
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tunnelspsessions = [self.spsessions[0], self.spsessions[1]]
        self.traffic_src1 = self.drive_data['traffic_src'][0]
        self.traffic_dst1 = self.drive_data['traffic_dst'][0]
        self.flow_src_ip1 = self.drive_data['flow_src_ip'][0]
        self.flow_dst_ip1 = self.drive_data['flow_dst_ip'][0]
        self.beyond920 = compareApplianceVersion(self.spsessions[0], "9.2.0")
        self.init()
        self.step.genInfo("Completed Initial setup")
        self.tunnel = "Passthrough_wan0"
        self.appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.nepk1 = ''
        self.nepk2 = ''
        for appliance in self.appliances:
            if 'ECVA' in appliance['hostName']:
                self.nepk1 = appliance['id']
            elif 'ECVB' in appliance['hostName']:
                self.nepk2 = appliance['id']


    def createBIO_vrf(self, BIOdetail=None,count=1):
        self.step.genStep("Creating overlays")
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        bioID = []
        if BIOdetail is None:
            for i in range(1,count+1):
                overlay = "Overlay_Testol0"+"%s" % i
                BIOdetail = {'name': "Testol0"+"%s" % i,
                                  'wanPorts': {"primary": ['1', '7'], "backup": []},
                                  'boostTraffic': True,
                                  'overlayFallbackOption': '1',
                                  'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                                     "localBreakout": {"primary": ["2"], "backup": []}},
                                  'match': {
                                      "overlayAcl": "{\"data\":{\"%s\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}" % overlay}}

                ol_id = self.gmsrest.addOverlay(BIOdetail)
                bioID.append(ol_id)
                self.step.genInfo("Overlays created %s" % i)
                self.gmsrest.addApplyOverlays(overlayid=ol_id)
        else:
            for overlay in BIOdetail:
                ol_id = self.gmsrest.addOverlay(overlay)
                #self.step.genInfo("Overlays created %s" % i)
                self.gmsrest.addApplyOverlays(overlayid=ol_id)
                bioID.append(ol_id)
        return bioID

    def get_segOverlay(self):
       self.step.genInfo("Fetching existing segments ")
       segments = getGmsRestSession(GmsRestURL.VRF_SEGMENTS_Overlays)
       return segments

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.abortTraffic()
            self.resetFlows()
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


    def createPtTunnel(self,mode="no_encap" , destination="" , source="" ,sp=None,ipsec_enable=False,):
        if sp == None:
            sp =  self.sps[0]
        tunnel = {
                self.tunnel:
                    {
                        "admin": "up",
                        "alias": "Passthrough_MPLS1_wan0_"+self.tunnel.split('_')[-1],
                        "auto_mtu": True,
                        "ctrl_pkt": {
                            "dscp": "be"
                        },
                        "gms_marked": False,
                        "gre_proto": 2048,
                        "id2": 0,
                        "ipsec_arc_window": "8192",
                        "ipsec_enable": ipsec_enable,
                        "presharedkey": lab_credentials.get('ipsec_psk'),
                        "ipsec_udp_sport": "",
                        "ipsec_udp_dport": "",
                        "orch_tid": [
                            0,
                            0,
                            0,
                            0,
                            0,
                            0,
                            0,
                            0,
                            0,
                            0,
                            0,
                            0,
                            0,
                            0,
                            0,
                            0
                        ],
                        "ipsec": {
                            "security": {
                                "ah": {
                                    "algorithm": "sha1"
                                },
                                "esp": {
                                    "algorithm": ""
                                }
                            },
                            "mode": "transport",
                            "exchange_mode": "aggressive",
                            "ike_aalg": "sha1",
                            "ike_ealg": "default",
                            "dhgroup": "2",
                            "pfs": True,
                            "pfsgroup": "2",
                            "ike_prf": "auto",
                            "ipsec_suite_b": "none",
                            "id_type": "address",
                            "ike_version": 2,
                            "esn": False,
                            "id_str": "",
                            "dpd_delay": 10,
                            "dpd_retry": 3,
                            "ike_lifetime": 360,
                            "lifetime": 360,
                            "lifebytes": 0,
                            "ike_id_local": "",
                            "ike_id_remote": ""
                        },
                        "max_bw": 0,
                        "max_bw_auto": True,
                        "max_bw_unshaped": False,
                        "min_bw": 100,
                        "mode": mode,
                        "mtu": 1500,
                        "peername": "",
                        "nat_mode": "none",
                        "pkt": {
                            "coalesce_enable": True,
                            "coalesce_wait": 0,
                            "fec_enable_str": "disable",
                            "fec_reset_intvl": 10,
                            "fec_max_ratio": 10,
                            "fec_min_ratio": 0,
                            "frag_enable": True,
                            "reorder_wait": 100
                        },
                        "tag_name": "",
                        "threshold": {
                            "fastfail": 0,
                            "fastfail-wait-base": 150,
                            "fastfail-wait-rtt": 2,
                            "jitter": 0,
                            "latency": 0,
                            "loss": 0,
                            "retry_count": 30
                        },
                        "type": "static",
                        "udp_dest_port": 4163,
                        "udp_flows": 256,
                        "local_vrf": 0,
                        "source": source,
                        "destination": destination
                    }

        }
        appliancePostBySp(RestURL.THIRD_PARTY_TUNNELS_CONFIG, tunnel, sp)

    def addpolicyroute(self, sp=None, spsession=None, passthrough_tunnel="", map="map1", default=False,passthrough_deftunnel=False):
        self.step.genStep("Delete Route policy route for passthrough tunnels.")
        self.spsessions[0].execute("no route-map map1 10")
        self.step.genStep("Add policy route for passthrough tunnels.")
        if sp is None:
            sp = self.sp1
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
                spsession = self.tunnelspsessions[0]
            spsession.execute("no cli session paging enable")
            response = spsession.execute("show tunnel brief")
            assert_true(passthrough_tunnel in response, "Expected Tunnel not found")
            pattern = 'Tunnel ' + passthrough_tunnel + r'.*'
            tun_name = re.search(pattern, response).group()
            if passthrough_deftunnel == True:
                assert_true("passThrough_" in tun_name, "Expected passthrough tunnel name not found")
            else:
                assert_true("Passthrough_MPLS1_wan0" in tun_name, "Expected passthrough tunnel name not found")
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
                              "self": 0,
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


    def deletePassthroughTunnel(self,passthrough_tunnel="",sess=None):
        self.step.genStep('Delete Passthrough Tunnel on appliance')
        if sess == None:
            sess = self.spsessions[0]
        sess.execute('no interface tunnel %s' % passthrough_tunnel)
        time.sleep(10)




