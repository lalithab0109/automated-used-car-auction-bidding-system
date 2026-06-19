import os
import joblib
import numpy as np
import pandas as pd
import warnings


class LiveAuctionAgent:

    def __init__(self):

        
        self.bankroll = 500000.0

        
        self.predicted_value = 0.0

        
        self.round_number = 0

        
        base_path = os.path.dirname(
            os.path.abspath(__file__)
        )

        
        with warnings.catch_warnings():

            warnings.simplefilter("ignore")

            self.model = joblib.load(
                os.path.join(
                    base_path,
                    "model_LalithasreeB.pkl"
                )
            )

            self.encoders = joblib.load(
                os.path.join(
                    base_path,
                    "encoders_LalithasreeB.pkl"
                )
            )

    def analyze_item(self, item_features: dict):

        
        df = pd.DataFrame([item_features])

        
        categorical_cols = [

            'make',
            'model',
            'trim',
            'body',
            'state',
            'color',
            'interior'

        ]

        numeric_cols = [

            'year',
            'condition',
            'odometer'

        ]

        
        for col in categorical_cols:

            if col not in df.columns:
                df[col] = 'unknown'

            df[col] = df[col].fillna(
                'unknown'
            )

       
        for col in numeric_cols:

            if col not in df.columns:
                df[col] = 0

            df[col] = df[col].fillna(0)

        
        
        df['usage_intensity'] = (

            df['odometer']
            / df['year']

        )

        #transmission-one hot encoding
        transmission = str(

            item_features.get(
                'transmission',
                'unknown'
            )

        ).lower()

        df['transmission_manual'] = (

            1 if transmission == 'manual'
            else 0

        )

        df['transmission_unknown'] = (

            1 if transmission == 'unknown'
            else 0

        )

        #label encoding
        for col in categorical_cols:

            value = str(
                df[col].iloc[0]
            )

            encoder = self.encoders[col]

           
            if value not in encoder.classes_:
                value = 'unknown'

            encoded_value = encoder.transform(
                [value]
            )[0]

            df[col] = encoded_value

        
        feature_order = [

            'year',
            'make',
            'model',
            'trim',
            'body',
            'state',
            'condition',
            'odometer',
            'color',
            'interior',
            'usage_intensity',
            'transmission_manual',
            'transmission_unknown'

        ]

        input_data = df[feature_order]

        input_array = np.array(
            input_data
        )

        

        with warnings.catch_warnings():

            warnings.simplefilter("ignore")

            prediction = self.model.predict(
                input_array
            )

            self.predicted_value = float(
                prediction[0]
            )

        
        self.round_number = 0

    def place_bid(
    self,
    current_highest_bid: float
) -> float:

    # Maximum safe bid
        my_max_price = (

            self.predicted_value * 0.88

        )

        # Dynamic deterministic bid sequence
        increment = (

            50

            # Higher-value cars
            # get larger bid jumps
            + (0.005 * self.predicted_value)

            # Aggression increases
            # with auction rounds
            + (10 * self.round_number)

            # Larger bankroll allows
            # more confident bidding
            + (0.0001 * self.bankroll)

        )

        # Next bid amount
        my_next_bid = (

            current_highest_bid
            + increment

        )

        # Tracking auction rounds internally
        self.round_number += 1

        # Bid decision
        if (

            my_next_bid <= my_max_price
            and my_next_bid <= self.bankroll

        ):

            return round(float(my_next_bid), 2)

        # Fold if unsafe
        return 0.0

    def auction_result(

        self,
        won,
        winning_bid,
        actual_price,
        current_bankroll

    ):

        self.bankroll = current_bankroll

        self.round_number = 0

        