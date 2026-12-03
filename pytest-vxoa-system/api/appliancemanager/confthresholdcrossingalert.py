from api.appliancemanager.appliancemgmt import ApplianceMgmt
from api.common.appliancerestsession import RestURL,applianceGet
import logging
logger=logging.getLogger(__name__)

class Thresholdcrossingalerts(ApplianceMgmt):
    def __init__(self):
        super(Thresholdcrossingalerts, self).__init__(["Configuration", "Threshold Crossing Alerts"])
        self.el = self.be.el['vxoa_conf_threshold_crossing_alert']
        self.tb(index=self.el['table hdr_name'])
    
    def parseTCARest(self, rest):
        results = []
        for key in list(rest.keys()):
            name = rest[key]['UI']['descr']
            units = rest[key]['UI']['units']
            if "%" in units:
                if "tenth %" in units:
                    rr = str(int(rest[key]['dft']['rising']['raiseVal'])/10) + "%"
                    rc = str(int(rest[key]['dft']['rising']['clearVal'])/10) + "%"
                    fr = str(int(rest[key]["dft"]["falling"]["raiseVal"])/10) + "%"
                    fc = str(int(rest[key]["dft"]["falling"]["clearVal"])/10) + "%"
                
                else:
                    rr = str(rest[key]['dft']['rising']['raiseVal']) + "%"
                    rc = str(rest[key]['dft']['rising']['clearVal']) + "%"
                    fr = str(rest[key]["dft"]["falling"]["raiseVal"]) + "%"
                    fc = str(rest[key]["dft"]["falling"]["clearVal"]) + "%"
            else:
                rr = str(rest[key]['dft']['rising']['raiseVal']) + " " + rest[key]['UI']['units']
                rc = str(rest[key]['dft']['rising']['clearVal']) + " " + rest[key]['UI']['units']
                fr = str(rest[key]["dft"]["falling"]["raiseVal"]) + " " + rest[key]['UI']['units']
                fc = str(rest[key]["dft"]["falling"]["clearVal"]) + " " + rest[key]['UI']['units']
                
            rs = str(rest[key]["dft"]["rising"]["sustain"] + 1)
            ri = rest[key]["dft"]["rising"]["is_set"]
            fs = str(rest[key]["dft"]["falling"]["sustain"] + 1)
            fi = rest[key]["dft"]["falling"]["is_set"]
            
            results.append([name, rr, rc, rs, ri, fr, fc, fs, fi])
        logger.info("Mgt Routes: %s" % results)
        return results
