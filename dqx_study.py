# Databricks notebook source
# MAGIC %pip install pytest
# MAGIC %pip install pytest chispa
# MAGIC %pip install databricks-labs-dqx

# COMMAND ----------

dbutils.library.restartPython()

# COMMAND ----------

import pytest
from chispa.dataframe_comparer import assert_df_equality
from databricks.labs.dqx.check_funcs import is_not_null_and_not_empty
from databricks.labs.dqx.engine import DQEngine
from databricks.labs.dqx.rule import DQRowRule
from databricks.labs.dqx.schema import dq_result_schema


@pytest.fixture
def debug_env_name():
    return "ws"  # Specify the name of the target environment from ~/.databricks/debug-env.json


def test_dq(ws, spark): # use ws and spark pytester fixtures to initialize workspace client and spark session
    schema = "a: int, b: int, c: int"
    expected_schema = schema + f", _errors: {dq_result_schema.simpleString()}, _warnings: {dq_result_schema.simpleString()}"
    test_df = spark.createDataFrame([[1, 3, 3]], schema)

    checks = [
      DQRowRule(name="col_a_is_null_or_empty", criticality="warn", check_func=is_not_null_and_not_empty, column="a"),
      DQRowRule(name="col_b_is_null_or_empty", criticality="error", check_func=is_not_null_and_not_empty, column="b"),
    ]

    dq_engine = DQEngine(ws)
    df = dq_engine.apply_checks(test_df, checks)

    expected_df = spark.createDataFrame([[1, 3, 3, None, None]], expected_schema)
    assert_df_equality(df, expected_df)

# COMMAND ----------

