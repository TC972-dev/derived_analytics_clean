from services.cms import run_cms_proxy
import logging

def run():
    logging.info("CMS proxy job start")
    run_cms_proxy()
    logging.info("CMS proxy job end")