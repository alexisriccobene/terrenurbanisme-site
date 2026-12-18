select r.typezone, count(*) from terrains_rows(array['2A288','2A247','2A114','2B251','33063','06088']) r group by 1 order by 2 desc;
