import lab_credentials
from api.common.apmgm_dependency import *
#from api.common.temp_dependency import *
from api.common.cli_dependency import *
import pprint

class OSPF_lib(object):
    def __init__(self, sphandle, sps):
        self.sphandle = sphandle
        self.sps = sps
        self.beyond_821x = compareApplianceVersion(self.sphandle, (lab_credentials.get('ip_0368')))
        logging.info("self.beyond_821x: %s" % self.beyond_821x)

    def config_SP_OSPF(self, ospfc, sp_idx=0):
        self.ospfc = ospfc
        for x in self.ospfc:
            x = x.strip()
            self.sphandle.execute(x, timeout=60)

    def configStaticRouteOnSP(self, exp_sn, exp_nh, adv_sps, adv_bgp, adv_ospf, set_priority=5, set_sp=0):
        subnet_cfg = {
            'exp_sn': exp_sn,
            'exp_nh': exp_nh,
            'adv_sps': adv_sps,
            'adv_bgp': adv_bgp,
            'adv_ospf': adv_ospf,
            'set_sp': set_sp,
            'set_priority': set_priority
        }
        logging.info("Config a static route subnet_cfg: %s" % subnet_cfg)
        set_subnet_cmd = ['subnet %s nexthop %s' % (exp_sn, exp_nh)]
        self.config_SP_OSPF(set_subnet_cmd)
        if not self.beyond_821x:
            set_subnet_cmd = [
                'subnet %s nexthop %s advertize %s' % (exp_sn, exp_nh, adv_sps),
                'subnet %s nexthop %s advertize-bgp %s' % (exp_sn, exp_nh, adv_bgp),
                'subnet %s nexthop %s advertize-ospf %s' % (exp_sn, exp_nh, adv_ospf)
            ]
            self.config_SP_OSPF(set_subnet_cmd)
        else:
            # config route-map for user subnet
            set_match_str = 'prefix:%s,src_proto:local' % exp_sn
            set_setstr_sps = 'action:permit' if adv_sps == 'enable' else 'action:deny'
            set_setstr_bgp = 'action:permit' if adv_bgp == 'enable' else 'action:deny'
            set_setstr_ospf = 'action:permit' if adv_ospf == 'enable' else 'action:deny'
            set_subnet_cmd = [
                # subnet shared
                'rtmap custom_rtmap_to_subsh %s match matchstr %s' % (set_priority, set_match_str),
                'rtmap custom_rtmap_to_subsh %s set setstr %s' % (set_priority, set_setstr_sps),
                # ospf
                'rtmap custom_rtmap_to_ospf %s match matchstr %s' % (set_priority, set_match_str),
                'rtmap custom_rtmap_to_ospf %s set setstr %s' % (set_priority, set_setstr_ospf)
            ]
            self.config_SP_OSPF(set_subnet_cmd)
            # set bgp outbound route-map rule for user route
            rtmap_outbound = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, self.sps[set_sp])
            logging.info("rtmap_outbound(before): %s" % rtmap_outbound)
            for key in rtmap_outbound:
                if str(key).endswith('_out'):
                    rtmap_outbound[str(key)]["prio"][str(set_priority)] = {
                        "gms_marked": False,
                        "enabled": True,
                        "comment": "",
                        "match": {
                            "prefix": exp_sn,
                            "src_proto": "local"
                        },
                        "set": {
                            "action": "permit" if adv_bgp == "enable" else "deny"
                        }
                    }
            logging.info("rtmap_outbound(after): %s" % rtmap_outbound)
            ret_bgp_out = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, rtmap_outbound, self.sps[set_sp])
            logging.info("ret_bgp_out: %s" % ret_bgp_out)
            time.sleep(5)

    def configRouteMapOnSP(self, nbr_ip, sp_idx=0):
        # use REST API to config route-map
        # inbound
        nbr_rtmap_in = "bgp_%s_in" % str(nbr_ip).strip().replace('.', '')
        rtmap_inbound = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, self.sps[sp_idx])
        logging.info("rtmap_inbound(before): %s" % rtmap_inbound)
        if nbr_rtmap_in not in rtmap_inbound:
            rtmap_inbound[str(nbr_rtmap_in)] = {
                "map_type": "bgp-inbound",
                "prio": {
                    "10": {
                        "gms_marked": False,
                        "enabled": True,
                        "comment": "",
                        "match": {
                            "src_proto": "bgp"
                        },
                        "set": {
                            "action": "permit"
                        }
                    }
                }
            }
            logging.info("rtmap_inbound(changed): %s" % rtmap_inbound)
            ret_bgp_in = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, rtmap_inbound, self.sps[sp_idx])
            logging.info("ret_bgp_in: %s" % ret_bgp_in)
        logging.info("rtmap_inbound(after): %s" % rtmap_inbound)
        time.sleep(5)
        # outbound
        nbr_rtmap_out = "bgp_%s_out" % str(nbr_ip).strip().replace('.', '')
        rtmap_outbound = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, self.sps[sp_idx])
        logging.info("rtmap_outbound(before): %s" % rtmap_outbound)
        if nbr_rtmap_out not in rtmap_outbound:
            rtmap_outbound[str(nbr_rtmap_out)] = {
                "map_type": "bgp-outbound",
                "prio": {}
            }
            # add a custom route-map with 5 rules to permit all type of routes
            for num, rule_proto in enumerate(['local', 'subshare', 'bgp', 'ospf', 'ss-bgp', 'ss-ospf']):
                rule_pri = (num + 1) * 10
                rtmap_outbound[str(nbr_rtmap_out)]["prio"][str(rule_pri)] = {
                    "gms_marked": False, "enabled": True, "comment": "",
                    "match": {"src_proto": str(rule_proto)},
                    "set": {"action": "permit"}
                }
            logging.info("rtmap_outbound(changed): %s" % rtmap_outbound)
            ret_bgp_out = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, rtmap_outbound, self.sps[sp_idx])
            logging.info("ret_bgp_out: %s" % ret_bgp_out)
        logging.info("rtmap_outbound(after): %s" % rtmap_outbound)
        time.sleep(5)
        # config bgp peer inbound/outbound route map
        self.sphandle.execute("bgp neighbor %s route-map %s inbound" % (nbr_ip, nbr_rtmap_in), timeout=60)
        self.sphandle.execute("bgp neighbor %s route-map %s outbound" % (nbr_ip, nbr_rtmap_out), timeout=60)
        logging.info("nbr_rtmap_in: %s" % nbr_rtmap_in)
        logging.info("nbr_rtmap_out: %s" % nbr_rtmap_out)

    def configBGPOutboundRouteMapOnSP(self, set_sp=0, src_proto='local', set_action='deny', prefix=''):
        # set bgp outbound route-map rule
        rtmap_outbound = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, self.sps[set_sp])
        logging.info("rtmap_outbound(before): %s" % rtmap_outbound)
        for key in rtmap_outbound:
            if str(key).endswith('_out'):
                for num in rtmap_outbound[str(key)]["prio"]:
                    if rtmap_outbound[str(key)]["prio"][str(num)]["match"]["src_proto"] == src_proto:
                        if prefix != '':
                            rtmap_outbound[str(key)]["prio"]["1"] = {
                                "gms_marked": False,
                                "enabled": True,
                                "comment": "",
                                "match": {
                                    "prefix": str(prefix),
                                    "src_proto": str(src_proto)
                                },
                                "set": {
                                    "action": str(set_action)
                                }
                            }
                        else:
                            rtmap_outbound[str(key)]["prio"][str(num)]["set"]["action"] = set_action
        logging.info("rtmap_outbound(after): %s" % rtmap_outbound)
        ret_bgp_out = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, rtmap_outbound, self.sps[set_sp])
        logging.info("ret_bgp_out: %s" % ret_bgp_out)
        time.sleep(5)

    def getOSPFNeighbor_Info(self):
        self.out1 = self.sphandle.execute('show ospf neighbor')
        print("\n\n\n")
        self.out2=self.out1.split('\n')
        self.neiDict={}
        for x in self.out2:
            m1=re.search("Number of neighbors:\s(\d+)",x)
            if m1 != None:
                self.numNeighbor=m1.group(1)
                self.neiDict['Number_of_Neighbors']=self.numNeighbor
                break
        y=0
        for x in self.out2:
            m2=re.search("Neighbor Router ID\s+:\s(\d+.\d+.\d+.\d+)",x)
            if m2 != None:
                self.neiDict[('Neighbor_Router_Id_%s' % y)]=m2.group(1)
                y+=1
        y=0
        for x in self.out2:
            m2=re.search("Priority\s+:\s(\d+)", x)
            if m2 != None:
                self.neiDict[('Priority_%s' % y)]=m2.group(1)
                y+=1
        y=0
        for x in self.out2:
            m2=re.search("Admin Status\s+:\s(\w+\s\w+)",x)
            if m2 != None:
                self.neiDict[('Admin_Status_%s' % y)]=m2.group(1)
                y+=1
        y=0
        for x in self.out2:
            m2=re.search("Neighbor State\s+:\s(\w+)", x)
            if m2 != None:
                self.neiDict[('Neighbor_State_%s' % y)]=m2.group(1)
                y+=1
        y=0
        for x in self.out2:
            m2=re.search("Neighbor Operation Status\s+:\s(\w+)", x)
            if m2 != None:
                self.neiDict[('Neighbor_Operation_Status_%s' % y)]=m2.group(1)
                y+=1
        y=0
        for x in self.out2:
            m2=re.search("Area\s+:\s(\d+.\d+.\d+.\d+)",x)
            if m2 != None:
                self.neiDict[('Area_%s' % y)]=m2.group(1)
                y+=1
        y=0
        for x in self.out2:
            m2=re.search("Dead Time\s+:\s(\d+)", x)
            if m2 != None:
                self.neiDict[('DeadTIme_%s' % y)]=m2.group(1)
                y+=1
        y=0
        for x in self.out2:
            m2=re.search("Neighbor IP Addr\s+:\s(\d+.\d+.\d+.\d+)",x)
            if m2 != None:
                self.neiDict[('Neighbor_IP_Addr_%s' % y)]= m2.group(1)
                y+=1
        y=0
        for x in self.out2:
            m2=re.search("Local Interface IP Addr\s+:\s(\d+.\d+.\d+.\d+)",x)
            if m2 != None:
                self.neiDict[('Local_interface_IP_Addr_%s' % y)]=m2.group(1)
                y+=1
        y=0
        for x in self.out2:
            m2=re.search("Hello Suppressed\s+:\s(\d+)",x)
            if m2 != None:
                self.neiDict[('Hello_Suppressed_%s' % y)]=m2.group(1)
                y+=1
        y=0
        for x in self.out2:
             m2=re.search("Num Neighbor Events\s+:\s(\d+)",x)
             if m2 != None:
                self.neiDict[('Num_Neighbor_Events_%s' % y)]=m2.group(1)
                y+=1
        y=0
        for x in self.out2:
             m2=re.search("Designated router state\s+:\s([a-zA-Z ]+)",x)
             if m2 != None:
                self.neiDict[('Designated_router_state_%s' % y)]=m2.group(1)
                y+=1
        pp=pprint.PrettyPrinter(indent=4)
        pp.pprint(self.neiDict)
        return self.neiDict

    def ChkOSPFNeighbor_State(self, ipaddr):
        self.ipaddr=ipaddr
        self.found=0
        for k, v in list(self.neiDict.items()):
            if v == self.ipaddr:
                self.name=k
                self.found=1
                break
        if self.found == 1:
            m1=re.search('Neighbor_Router_Id_(\d+)',self.name)
            if m1 != None:
                self.recnum=m1.group(1)
                print("The recnum : %s" % self.recnum)
                for k, v in list(self.neiDict.items()):
                    if k == ('Neighbor_State_%s' % self.recnum):
                        if v == 'Up':
                            self.step.genInfo(" == OSPF NEIGHBOR %s IS ESTABLISHED, UP, ADMIN UP == " % self.ipaddr)
                            self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.ipaddr)
                            self.isup='yes'
        else:
            self.step.genInfo(" == OSPF NEIGHBOR %s IS NOT ESTABLISHED == " % self.ipaddr)  
            self.step.genStep("OSPF neighbor %s, State is NOT up" % self.ipaddr)  
            self.isup='no'
        return self.isup
