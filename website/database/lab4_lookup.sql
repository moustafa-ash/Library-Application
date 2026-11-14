-- Run once after upgrading an existing Lab 3 catalog.
USE library;
INSERT INTO PUBLISHER (name,country) VALUES ('Nile Press','Egypt'),('London Books','UK'),('Global Press','USA');
INSERT INTO CATEGORY (name) VALUES ('Fiction'),('History'),('Literature');
